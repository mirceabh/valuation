"""
Fetches all financial data needed by the valuation models.
Primary source: FMP (Financial Modeling Prep) when FMP_API_KEY is set.
Fallback: yfinance (no API key required).
"""

import os
import numpy as np
import requests
import yfinance as yf
import requests_cache

_session = requests_cache.CachedSession("yfinance.cache", expire_after=3600)
_session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
})

_FMP_BASE = "https://financialmodelingprep.com/stable"


# ── Public entry point ────────────────────────────────────────────────────────

def get_financial_data(ticker: str) -> dict:
    """
    Returns a unified dict with all financial metrics for the given ticker.
    Raises ValueError if the ticker is not found or data is unavailable.
    """
    fmp_key = os.getenv("FMP_API_KEY", "").strip()
    if fmp_key:
        return _get_fmp_data(ticker.upper(), fmp_key)
    return _get_yfinance_data(ticker.upper())


# ── FMP source ────────────────────────────────────────────────────────────────

def _fmp_get(endpoint: str, api_key: str, required: bool = True, **params) -> list | dict:
    qs = "&".join(f"{k}={v}" for k, v in params.items())
    url = f"{_FMP_BASE}/{endpoint}?apikey={api_key}&{qs}" if qs else f"{_FMP_BASE}/{endpoint}?apikey={api_key}"
    resp = requests.get(url, timeout=15)
    if not required and resp.status_code in (402, 403):
        return []
    resp.raise_for_status()
    return resp.json()


def _get_fmp_data(ticker: str, api_key: str) -> dict:
    profile_list  = _fmp_get("profile",                   api_key, symbol=ticker)
    if not profile_list or isinstance(profile_list, dict):
        raise ValueError(f"Ticker '{ticker}' not found in FMP.")
    p = profile_list[0]
    if not p.get("price"):
        raise ValueError(f"Ticker '{ticker}' not found or market data unavailable.")

    # Financial statements — may be paywalled on free tier; all are optional
    income_list   = _fmp_get("income-statement",        api_key, required=False, symbol=ticker, limit=3)
    balance_list  = _fmp_get("balance-sheet-statement", api_key, required=False, symbol=ticker, limit=1)
    cashflow_list = _fmp_get("cash-flow-statement",     api_key, required=False, symbol=ticker, limit=5)
    metrics_list  = _fmp_get("key-metrics-ttm",         api_key, symbol=ticker)

    i   = income_list[0]  if income_list  and isinstance(income_list,  list) else {}
    b   = balance_list[0] if balance_list and isinstance(balance_list, list) else {}
    cf0 = cashflow_list[0] if cashflow_list and isinstance(cashflow_list, list) else {}
    m   = metrics_list[0] if metrics_list and isinstance(metrics_list, list) else {}

    # Shares — profile has no sharesOutstanding on stable; derive from mktCap/price
    shares_raw = _f(p.get("sharesOutstanding") or p.get("outstandingShares"))
    if not shares_raw:
        price_val = _f(p.get("price"))
        mkt_cap   = _f(p.get("mktCap") or p.get("marketCap"))
        shares_raw = mkt_cap / price_val if price_val > 0 else 0
    shares = shares_raw or 1

    # EPS — prefer income statement, fall back to profile
    eps_ttm = _f(i.get("eps") or i.get("epsDiluted") or p.get("eps"))

    # EPS growth — CAGR from multi-year income statements when available
    eps_growth = 0.05
    if isinstance(income_list, list) and len(income_list) >= 2:
        eps_vals = [_f(x.get("eps") or x.get("epsDiluted")) for x in income_list]
        eps_vals = [e for e in eps_vals if e > 0]
        if len(eps_vals) >= 2:
            n = len(eps_vals) - 1
            eps_growth = max(-0.5, min(0.5, (eps_vals[0] / eps_vals[-1]) ** (1 / n) - 1))

    # Revenue — income statement → key-metrics per-share × shares
    revenue = _f(i.get("revenue"))
    if not revenue:
        rps = _f(m.get("revenuePerShareTTM"))
        revenue = rps * shares if rps else 0

    # FCF history
    fcf_history = []
    for cf in (cashflow_list if isinstance(cashflow_list, list) else []):
        fcf = cf.get("freeCashFlow") or (
            (cf.get("operatingCashFlow") or 0) - abs(cf.get("capitalExpenditure") or 0)
        )
        if fcf is not None:
            fcf_history.append(float(fcf))
    # Fall back to FCF per share from key-metrics when cash flow statement unavailable
    if not fcf_history:
        fcf_ps = _f(m.get("freeCashFlowPerShareTTM"))
        if fcf_ps:
            fcf_history = [fcf_ps * shares]

    # Balance sheet fields
    total_debt          = _f(b.get("totalDebt") or b.get("longTermDebt"))
    total_cash          = _f(b.get("cashAndCashEquivalents") or b.get("cashAndShortTermInvestments"))
    total_assets        = _f(b.get("totalAssets"))
    stockholders_equity = _f(b.get("totalStockholdersEquity"))
    total_liabilities   = total_assets - stockholders_equity
    net_debt            = _f(b.get("netDebt")) if b.get("netDebt") is not None else (total_debt - total_cash)

    # Book value per share — balance sheet → key-metrics fallback
    bvps = (stockholders_equity / shares) if stockholders_equity else _f(m.get("bookValuePerShareTTM"))

    # Dividend fields — profile has lastDividend on stable API
    dividend_rate  = _f(p.get("lastDividend") or p.get("lastDiv"))
    price_val      = _f(p.get("price"))
    dividend_yield = dividend_rate / price_val if price_val > 0 else 0
    payout_ratio   = dividend_rate / eps_ttm if eps_ttm > 0 else 0

    return {
        # Identity
        "ticker":   ticker,
        "name":     p.get("companyName") or ticker,
        "sector":   p.get("sector") or "Unknown",
        "industry": p.get("industry") or "Unknown",
        # Price & market
        "current_price":      _f(p.get("price")),
        "market_cap":         _f(p.get("mktCap") or p.get("marketCap")),
        "shares_outstanding": shares,
        "enterprise_value":   _f(m.get("enterpriseValueTTM") or p.get("enterpriseValue")),
        # Earnings
        "eps_ttm":        eps_ttm,
        "eps_forward":    _f(p.get("forwardEps")) or eps_ttm,
        "eps_growth_rate": abs(eps_growth) if eps_growth else 0.05,
        "net_income":     _f(i.get("netIncome")) or (eps_ttm * shares),
        # Revenue
        "revenue":            revenue,
        "revenue_per_share":  _f(m.get("revenuePerShareTTM")) or (revenue / shares if shares else 0),
        # Profitability
        "ebitda":          _f(i.get("ebitda") or p.get("ebitda") or m.get("ebitdaTTM")),
        "free_cash_flow":  _f(cf0.get("freeCashFlow")) or (fcf_history[0] if fcf_history else 0),
        "fcf_history":     fcf_history,
        # Balance sheet
        "book_value_per_share": bvps,
        "total_assets":         total_assets,
        "total_liabilities":    total_liabilities,
        "stockholders_equity":  stockholders_equity,
        "total_debt":           total_debt,
        "total_cash":           total_cash,
        "net_debt":             net_debt,
        # Risk
        "beta": _f(p.get("beta")) or 1.0,
        # Dividends
        "dividend_rate":  dividend_rate,
        "dividend_yield": dividend_yield,
        "payout_ratio":   payout_ratio,
    }


# ── yfinance fallback ─────────────────────────────────────────────────────────

def _get_yfinance_data(ticker: str) -> dict:
    t = yf.Ticker(ticker, session=_session)
    info = t.info

    price = info.get("currentPrice") or info.get("regularMarketPrice")
    if not price:
        raise ValueError(f"Ticker '{ticker}' not found or market data unavailable.")

    try:
        cashflow = t.cashflow
        fcf_history = _extract_fcf_history(cashflow)
    except Exception:
        fcf_history = []

    try:
        balance = t.balance_sheet
        total_assets        = _stmt_value(balance, "Total Assets")
        stockholders_equity = _stmt_value(balance, "Stockholders Equity")
        total_liabilities   = total_assets - stockholders_equity
    except Exception:
        total_assets = _f(info.get("totalAssets"))
        stockholders_equity = 0.0
        total_liabilities   = 0.0

    try:
        financials = t.financials
        net_income = _stmt_value(financials, "Net Income")
    except Exception:
        net_income = 0.0

    total_debt  = _f(info.get("totalDebt"))
    total_cash  = _f(info.get("totalCash"))
    shares      = _f(info.get("sharesOutstanding")) or 1
    revenue     = _f(info.get("totalRevenue"))
    ebitda      = _f(info.get("ebitda"))
    eps_growth  = _f(info.get("earningsGrowth") or info.get("revenueGrowth")) or 0.05
    bvps        = _f(info.get("bookValue"))
    revenue_per_share = _f(info.get("revenuePerShare")) or (revenue / shares if shares else 0)

    return {
        "ticker":   ticker,
        "name":     info.get("longName") or info.get("shortName", ticker),
        "sector":   info.get("sector", "Unknown"),
        "industry": info.get("industry", "Unknown"),
        "current_price":      float(price),
        "market_cap":         _f(info.get("marketCap")),
        "shares_outstanding": shares,
        "enterprise_value":   _f(info.get("enterpriseValue")),
        "eps_ttm":        _f(info.get("trailingEps")),
        "eps_forward":    _f(info.get("forwardEps")),
        "eps_growth_rate": abs(eps_growth),
        "net_income":     net_income,
        "revenue":            revenue,
        "revenue_per_share":  revenue_per_share,
        "ebitda":          ebitda,
        "free_cash_flow":  _f(info.get("freeCashflow")),
        "fcf_history":     fcf_history,
        "book_value_per_share": bvps,
        "total_assets":         total_assets,
        "total_liabilities":    total_liabilities,
        "stockholders_equity":  stockholders_equity,
        "total_debt":           total_debt,
        "total_cash":           total_cash,
        "net_debt":             total_debt - total_cash,
        "beta":           _f(info.get("beta")) or 1.0,
        "dividend_rate":  _f(info.get("dividendRate")),
        "dividend_yield": _f(info.get("dividendYield")),
        "payout_ratio":   _f(info.get("payoutRatio")),
    }


# ── Helpers ───────────────────────────────────────────────────────────────────

def _f(value, default: float = 0.0) -> float:
    """Safe float conversion, returns default on None/NaN."""
    if value is None:
        return default
    try:
        v = float(value)
        return default if (v != v) else v  # NaN check
    except (TypeError, ValueError):
        return default


def _stmt_value(df, row_keyword: str, default: float = 0.0) -> float:
    if df is None or df.empty:
        return default
    try:
        matches = [i for i in df.index if row_keyword.lower() in i.lower()]
        if matches:
            val = df.loc[matches[0]].iloc[0]
            return float(val) if not np.isnan(val) else default
    except Exception:
        pass
    return default


def _extract_fcf_history(cashflow) -> list[float]:
    if cashflow is None or cashflow.empty:
        return []
    try:
        ocf_row = next(
            (i for i in cashflow.index if "operating" in i.lower() and "cash" in i.lower()),
            None,
        )
        capex_row = next(
            (i for i in cashflow.index
             if any(k in i.lower() for k in ["capital expenditure", "purchase of property", "capex"])),
            None,
        )
        if ocf_row is None:
            return []
        ocf   = cashflow.loc[ocf_row].values
        capex = cashflow.loc[capex_row].values if capex_row else np.zeros(len(ocf))
        return [
            float(o) - abs(float(c))
            for o, c in zip(ocf, capex)
            if not (np.isnan(o) or np.isnan(c))
        ][:5]
    except Exception:
        return []
