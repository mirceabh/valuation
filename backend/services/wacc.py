"""
Weighted Average Cost of Capital (WACC) calculator.

  WACC = (E/V) * Re + (D/V) * Rd * (1 - T)
  Re   = Rf + β * ERP   (CAPM)
"""

# ── Constants (can be overridden via env in a future version) ─────────────────
RISK_FREE_RATE = 0.045       # 10Y US Treasury (~4.5%)
EQUITY_RISK_PREMIUM = 0.055  # Damodaran historical ERP
CORPORATE_TAX_RATE = 0.21    # US corporate tax rate
DEBT_SPREAD = 0.015          # Estimated spread over risk-free for cost of debt

WACC_MIN = 0.05
WACC_MAX = 0.20


def calculate_wacc(data: dict) -> float:
    beta = max(0.1, data.get("beta", 1.0) or 1.0)
    market_cap = data.get("market_cap", 0) or 0
    total_debt = data.get("total_debt", 0) or 0

    cost_of_equity = RISK_FREE_RATE + beta * EQUITY_RISK_PREMIUM
    cost_of_debt = RISK_FREE_RATE + DEBT_SPREAD

    total_capital = market_cap + total_debt
    if total_capital == 0:
        return cost_of_equity

    e_weight = market_cap / total_capital
    d_weight = total_debt / total_capital

    wacc = e_weight * cost_of_equity + d_weight * cost_of_debt * (1 - CORPORATE_TAX_RATE)
    return max(WACC_MIN, min(WACC_MAX, wacc))


def get_cost_of_equity(beta: float) -> float:
    return RISK_FREE_RATE + max(0.1, beta) * EQUITY_RISK_PREMIUM
