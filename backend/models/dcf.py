"""
Discounted Cash Flow (DCF) valuation.

Projects free cash flows for 10 years then adds a terminal value,
all discounted back at WACC.
"""

import numpy as np
from typing import Optional

TERMINAL_GROWTH = 0.025   # 2.5% perpetual growth rate
PROJECTION_YEARS = 10


def calculate(data: dict, wacc: float) -> Optional[dict]:
    shares = data.get("shares_outstanding", 0)
    net_debt = data.get("net_debt", 0)
    fcf_history = data.get("fcf_history", [])
    current_fcf = data.get("free_cash_flow", 0)

    if shares <= 0:
        return None

    # Choose base FCF
    if fcf_history and fcf_history[0] > 0:
        base_fcf = fcf_history[0]
    elif current_fcf and current_fcf > 0:
        base_fcf = current_fcf
    else:
        return None   # cannot run DCF without positive FCF

    # Estimate FCF growth rate
    growth_rate = _estimate_growth(fcf_history, data.get("eps_growth_rate", 0.05))

    # Cap growth so it doesn't exceed WACC + 5% (prevents model from blowing up)
    phase1_growth = min(growth_rate, wacc + 0.05)

    if wacc <= TERMINAL_GROWTH:
        return None   # terminal value formula breaks down

    # Project cash flows (gradual deceleration toward terminal growth)
    projected_fcf = []
    fcf = base_fcf
    for i in range(1, PROJECTION_YEARS + 1):
        t = i / PROJECTION_YEARS  # 0..1
        year_growth = phase1_growth * (1 - t) + TERMINAL_GROWTH * t
        year_growth = max(TERMINAL_GROWTH, year_growth)
        fcf = fcf * (1 + year_growth)
        projected_fcf.append(fcf)

    # PV of projected FCFs
    pv_fcfs = sum(cf / (1 + wacc) ** (i + 1) for i, cf in enumerate(projected_fcf))

    # Terminal value (Gordon Growth Model)
    tv = projected_fcf[-1] * (1 + TERMINAL_GROWTH) / (wacc - TERMINAL_GROWTH)
    pv_tv = tv / (1 + wacc) ** PROJECTION_YEARS

    enterprise_value = pv_fcfs + pv_tv
    equity_value = enterprise_value - net_debt
    fair_value = equity_value / shares

    if fair_value <= 0:
        return None

    return {
        "fair_value": round(fair_value, 2),
        "details": {
            "growth_rate_pct": round(phase1_growth * 100, 1),
            "wacc_pct": round(wacc * 100, 1),
            "terminal_growth_pct": round(TERMINAL_GROWTH * 100, 1),
            "base_fcf": round(base_fcf, 0),
        },
    }


def _estimate_growth(fcf_history: list, fallback: float) -> float:
    if len(fcf_history) >= 3:
        newest, oldest = fcf_history[0], fcf_history[-1]
        n = len(fcf_history) - 1
        if oldest > 0 and newest > 0:
            cagr = (newest / oldest) ** (1 / n) - 1
            return max(-0.05, min(0.30, cagr))
    return max(0.0, min(0.25, fallback or 0.05))
