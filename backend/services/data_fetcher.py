"""
Fetches all financial data needed by the valuation models.
Primary source: yfinance (no API key required).
"""

import numpy as np
import yfinance as yf
from typing import Optional


def get_financial_data(ticker: str) -> dict:
    """
    Returns a unified dict with all financial metrics for the given ticker.
    Raises ValueError if the ticker is not found.
    """
    t = yf.Ticker(ticker.upper())
    info = t.info

    price = info.get("currentPrice") or info.get("regularMarketPrice")
    if not price:
        raise ValueError(f"Ticker '{ticker}' not found or market data unavailable.")

    # ── Financial statements ──────────────────────────────────────────────────
    try:
        cashflow = t.cashflow
        fcf_history = _extract_fcf_history(cashflow)
    except Exception:
        fcf_history = []

    try:
        balance = t.balance_sheet
        total_assets = _stmt_value(balance, "Total Assets")
        stockholders_equity = _stmt_value(balance, "Stockholders Equity")
        total_liabilities = total_assets - stockholders_equity if total_assets else 0
    except Exception:
        total_assets = info.get("totalAssets", 0) or 0
        stockholders_equity = 0
        total_liabilities = 0

    try:
        financials = t.financials
        net_income = _stmt_value(financials, "Net Income")
    except Exception:
        net_income = 0

    # ── Scalar fields from info ───────────────────────────────────────────────
    total_debt = info.get("totalDebt", 0) or 0
    total_cash = info.get("totalCash", 0) or 0
    shares = info.get("sharesOutstanding", 0) or 0
    revenue = info.get("totalRevenue", 0) or 0
    ebitda = info.get("ebitda", 0) or 0
    eps_growth = info.get("earningsGrowth") or info.get("revenueGrowth") or 0.05
    bvps = info.get("bookValue", 0) or 0
    revenue_per_share = (
        info.get("revenuePerShare")
        or (revenue / shares if shares else 0)
    )

    return {
        # Identity
        "ticker": ticker.upper(),
        "name": info.get("longName") or info.get("shortName", ticker),
        "sector": info.get("sector", "Unknown"),
        "industry": info.get("industry", "Unknown"),
        # Price & market
        "current_price": float(price),
        "market_cap": info.get("marketCap", 0) or 0,
        "shares_outstanding": shares,
        "enterprise_value": info.get("enterpriseValue", 0) or 0,
        # Earnings
        "eps_ttm": info.get("trailingEps", 0) or 0,
        "eps_forward": info.get("forwardEps", 0) or 0,
        "eps_growth_rate": float(eps_growth),
        "net_income": net_income,
        # Revenue
        "revenue": revenue,
        "revenue_per_share": revenue_per_share,
        # Profitability
        "ebitda": ebitda,
        "free_cash_flow": info.get("freeCashflow", 0) or 0,
        "fcf_history": fcf_history,  # newest first, up to 5 years
        # Balance sheet
        "book_value_per_share": bvps,
        "total_assets": total_assets,
        "total_liabilities": total_liabilities,
        "stockholders_equity": stockholders_equity,
        "total_debt": total_debt,
        "total_cash": total_cash,
        "net_debt": total_debt - total_cash,
        # Risk
        "beta": info.get("beta", 1.0) or 1.0,
        # Dividends
        "dividend_rate": info.get("dividendRate", 0) or 0,
        "dividend_yield": info.get("dividendYield", 0) or 0,
        "payout_ratio": info.get("payoutRatio", 0) or 0,
    }


# ── Helpers ───────────────────────────────────────────────────────────────────

def _stmt_value(df, row_keyword: str, default: float = 0.0) -> float:
    """Return the most recent (first column) value matching row_keyword."""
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
    """
    Free Cash Flow = Operating Cash Flow - Capital Expenditures.
    Returns list sorted newest-first, up to 5 years.
    """
    if cashflow is None or cashflow.empty:
        return []
    try:
        ocf_row = next(
            (i for i in cashflow.index if "operating" in i.lower() and "cash" in i.lower()),
            None,
        )
        capex_row = next(
            (
                i for i in cashflow.index
                if any(k in i.lower() for k in ["capital expenditure", "purchase of property", "capex"])
            ),
            None,
        )
        if ocf_row is None:
            return []

        ocf = cashflow.loc[ocf_row].values
        capex = cashflow.loc[capex_row].values if capex_row else np.zeros(len(ocf))

        fcf = [
            float(o) - abs(float(c))
            for o, c in zip(ocf, capex)
            if not (np.isnan(o) or np.isnan(c))
        ]
        return fcf[:5]
    except Exception:
        return []
