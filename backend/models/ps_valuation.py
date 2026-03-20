"""
Price-to-Sales (P/S) valuation.

Useful for companies with negative or near-zero earnings.
Fair Value = Revenue Per Share * Sector P/S Multiple
"""

from typing import Optional

SECTOR_PS = {
    "Technology": 6.0,
    "Healthcare": 4.0,
    "Financial Services": 3.0,
    "Consumer Cyclical": 1.5,
    "Consumer Defensive": 1.5,
    "Industrials": 1.5,
    "Energy": 1.0,
    "Utilities": 1.5,
    "Real Estate": 5.0,
    "Basic Materials": 1.5,
    "Communication Services": 3.0,
    "Unknown": 2.5,
}


def calculate(data: dict) -> Optional[dict]:
    rps = data.get("revenue_per_share", 0)
    sector = data.get("sector", "Unknown")

    if not rps or rps <= 0:
        return None

    multiple = SECTOR_PS.get(sector, SECTOR_PS["Unknown"])
    fair_value = rps * multiple

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "revenue_per_share": round(rps, 2),
            "sector_ps_multiple": multiple,
            "sector": sector,
        },
    }
