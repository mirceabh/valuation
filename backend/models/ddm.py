"""
Dividend Discount Model (Gordon Growth Model).

Fair Value = D1 / (r - g)
  D1 = next year's expected dividend
  r  = cost of equity (CAPM)
  g  = dividend growth rate (estimated from payout ratio and ROE,
       or capped at a conservative rate)

Only applicable to dividend-paying companies.
"""

from typing import Optional
from services.wacc import get_cost_of_equity

TERMINAL_GROWTH_MAX = 0.06   # cap dividend growth at 6%
TERMINAL_GROWTH_MIN = 0.01   # floor


def calculate(data: dict) -> Optional[dict]:
    dividend_rate = data.get("dividend_rate", 0)
    if not dividend_rate or dividend_rate <= 0:
        return None   # not a dividend-paying company

    beta = data.get("beta", 1.0)
    cost_of_equity = get_cost_of_equity(beta)

    # Estimate sustainable dividend growth
    eps = data.get("eps_ttm", 0)
    payout = data.get("payout_ratio", 0)
    eps_growth = data.get("eps_growth_rate", 0.04)

    if eps > 0 and payout and 0 < payout < 1:
        retention = 1 - payout
        roe = (data.get("net_income", 0) / data.get("stockholders_equity", 1)) if data.get("stockholders_equity") else 0.10
        g = max(TERMINAL_GROWTH_MIN, min(TERMINAL_GROWTH_MAX, retention * roe))
    else:
        g = max(TERMINAL_GROWTH_MIN, min(TERMINAL_GROWTH_MAX, eps_growth * 0.5))

    if cost_of_equity <= g:
        return None   # model breaks when r <= g

    d1 = dividend_rate * (1 + g)
    fair_value = d1 / (cost_of_equity - g)

    if fair_value <= 0:
        return None

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "dividend_rate": round(dividend_rate, 2),
            "d1": round(d1, 2),
            "cost_of_equity_pct": round(cost_of_equity * 100, 1),
            "growth_rate_pct": round(g * 100, 1),
        },
    }
