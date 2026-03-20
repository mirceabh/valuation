"""
Price-to-Book (P/B) valuation.

Most meaningful for banks, insurance, and asset-heavy companies.
Fair Value = Book Value Per Share * Sector P/B Multiple
"""

from typing import Optional

SECTOR_PB = {
    "Technology": 7.0,
    "Healthcare": 4.5,
    "Financial Services": 1.5,
    "Consumer Cyclical": 3.5,
    "Consumer Defensive": 4.0,
    "Industrials": 3.0,
    "Energy": 2.0,
    "Utilities": 1.8,
    "Real Estate": 2.0,
    "Basic Materials": 2.0,
    "Communication Services": 3.0,
    "Unknown": 3.0,
}


def calculate(data: dict) -> Optional[dict]:
    bvps = data.get("book_value_per_share", 0)
    sector = data.get("sector", "Unknown")

    if not bvps or bvps <= 0:
        return None

    multiple = SECTOR_PB.get(sector, SECTOR_PB["Unknown"])
    fair_value = bvps * multiple

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "book_value_per_share": round(bvps, 2),
            "sector_pb_multiple": multiple,
            "sector": sector,
        },
    }
