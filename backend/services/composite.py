"""
Aggregates all method results into a composite valuation range.

Low  = 20th percentile of valid fair-value estimates
Base = median
High = 80th percentile
Margin of Safety = Base * 0.75 (25% discount)
"""

import numpy as np
from typing import Optional


UNDERVALUED_THRESHOLD = 0.85   # current_price < 85% of base → UNDERVALUED
OVERVALUED_THRESHOLD = 1.15    # current_price > 115% of base → OVERVALUED
MARGIN_OF_SAFETY = 0.75        # 25% discount on base value


def build_composite(
    methods: dict,
    current_price: float,
) -> tuple[dict, str]:
    """
    Returns (composite_dict, verdict_string).
    composite_dict keys: low, base, high, margin_of_safety_price
    """
    valid = [
        r["fair_value"]
        for r in methods.values()
        if r is not None and r.get("fair_value") and r["fair_value"] > 0
    ]

    if not valid:
        raise ValueError("No valid valuation method produced a result.")

    valid.sort()
    n = len(valid)

    if n >= 4:
        low = float(np.percentile(valid, 20))
        high = float(np.percentile(valid, 80))
    else:
        low = float(valid[0])
        high = float(valid[-1])

    base = float(np.median(valid))

    composite = {
        "low": round(low, 2),
        "base": round(base, 2),
        "high": round(high, 2),
        "margin_of_safety_price": round(base * MARGIN_OF_SAFETY, 2),
    }

    ratio = current_price / base if base else 1.0
    if ratio < UNDERVALUED_THRESHOLD:
        verdict = "UNDERVALUED"
    elif ratio > OVERVALUED_THRESHOLD:
        verdict = "OVERVALUED"
    else:
        verdict = "FAIRLY VALUED"

    return composite, verdict


def compute_upside(fair_value: Optional[float], current_price: float) -> Optional[float]:
    if fair_value is None or current_price <= 0:
        return None
    return round((fair_value - current_price) / current_price * 100, 1)
