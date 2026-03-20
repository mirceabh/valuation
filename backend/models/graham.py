"""
Benjamin Graham Intrinsic Value Formula (updated version).

  V = [EPS * (8.5 + 2g) * 4.4] / Y
    g = expected EPS growth rate (next 7–10 years, as %)
    Y = current yield on AAA corporate bonds (~4.5%)
"""

from typing import Optional

AAA_BOND_YIELD = 4.5   # % — approximate current AAA corporate bond yield


def calculate(data: dict) -> Optional[dict]:
    eps = data.get("eps_ttm", 0)
    growth = data.get("eps_growth_rate", 0)

    if not eps or eps <= 0:
        return None

    # Convert growth to percentage points, clamp to reasonable range
    g = max(0.0, min(25.0, (growth or 0.05) * 100))

    fair_value = (eps * (8.5 + 2 * g) * 4.4) / AAA_BOND_YIELD

    if fair_value <= 0:
        return None

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "eps_ttm": round(eps, 2),
            "growth_rate_pct": round(g, 1),
            "aaa_bond_yield_pct": AAA_BOND_YIELD,
        },
    }
