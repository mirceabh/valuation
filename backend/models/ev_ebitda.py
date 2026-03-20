"""
EV/EBITDA relative valuation.

Fair Value/Share = (EBITDA * Sector Multiple - Net Debt) / Shares
"""

from typing import Optional

SECTOR_EV_EBITDA = {
    "Technology": 20.0,
    "Healthcare": 16.0,
    "Financial Services": 12.0,
    "Consumer Cyclical": 12.0,
    "Consumer Defensive": 14.0,
    "Industrials": 13.0,
    "Energy": 8.0,
    "Utilities": 10.0,
    "Real Estate": 18.0,
    "Basic Materials": 10.0,
    "Communication Services": 14.0,
    "Unknown": 13.0,
}


def calculate(data: dict) -> Optional[dict]:
    ebitda = data.get("ebitda", 0)
    net_debt = data.get("net_debt", 0)
    shares = data.get("shares_outstanding", 0)
    sector = data.get("sector", "Unknown")

    if not ebitda or ebitda <= 0 or shares <= 0:
        return None

    multiple = SECTOR_EV_EBITDA.get(sector, SECTOR_EV_EBITDA["Unknown"])
    enterprise_value = ebitda * multiple
    equity_value = enterprise_value - net_debt
    fair_value = equity_value / shares

    if fair_value <= 0:
        return None

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "ebitda": round(ebitda, 0),
            "sector_multiple": multiple,
            "sector": sector,
        },
    }
