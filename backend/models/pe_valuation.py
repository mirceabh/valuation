"""
P/E and PEG relative valuation.

P/E:  Fair Value = EPS * Benchmark P/E
PEG:  Fair Value = EPS * EPS_growth_pct  (Peter Lynch: fair P/E = growth rate)
"""

from typing import Optional

# Sector-level median P/E benchmarks (fallback to broad market if unknown)
SECTOR_PE = {
    "Technology": 28.0,
    "Healthcare": 22.0,
    "Financial Services": 14.0,
    "Consumer Cyclical": 20.0,
    "Consumer Defensive": 22.0,
    "Industrials": 20.0,
    "Energy": 12.0,
    "Utilities": 18.0,
    "Real Estate": 25.0,
    "Basic Materials": 15.0,
    "Communication Services": 22.0,
    "Unknown": 20.0,
}


def calculate_pe(data: dict) -> Optional[dict]:
    eps = data.get("eps_ttm", 0)
    sector = data.get("sector", "Unknown")

    if not eps or eps <= 0:
        return None

    benchmark_pe = SECTOR_PE.get(sector, SECTOR_PE["Unknown"])
    fair_value = eps * benchmark_pe

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "eps_ttm": round(eps, 2),
            "benchmark_pe": benchmark_pe,
            "sector": sector,
        },
    }


def calculate_pe_forward(data: dict) -> Optional[dict]:
    eps_fwd = data.get("eps_forward", 0)
    sector = data.get("sector", "Unknown")

    if not eps_fwd or eps_fwd <= 0:
        return None

    benchmark_pe = SECTOR_PE.get(sector, SECTOR_PE["Unknown"])
    fair_value = eps_fwd * benchmark_pe

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "eps_forward": round(eps_fwd, 2),
            "benchmark_pe": benchmark_pe,
        },
    }


def calculate_peg(data: dict) -> Optional[dict]:
    eps = data.get("eps_ttm", 0)
    growth = data.get("eps_growth_rate", 0)

    if not eps or eps <= 0 or not growth or growth <= 0:
        return None

    growth_pct = growth * 100  # e.g. 0.15 → 15
    fair_pe = growth_pct       # Peter Lynch: fair P/E = growth rate (%)
    fair_value = eps * fair_pe

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "eps_ttm": round(eps, 2),
            "growth_rate_pct": round(growth_pct, 1),
            "fair_pe": round(fair_pe, 1),
        },
    }
