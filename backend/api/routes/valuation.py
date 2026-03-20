"""
Valuation endpoints.

POST /api/valuation/{ticker}  — run fresh valuation (ignores cache)
GET  /api/valuation/{ticker}  — return latest cached/stored result
GET  /api/valuation            — list all past valuations
"""

import json
import os
from datetime import datetime, timezone

import redis
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from db.database import get_db
from db import crud, schemas
from services import data_fetcher
from services.wacc import calculate_wacc
from services.composite import build_composite, compute_upside
from models import dcf, pe_valuation, ev_ebitda, pb_valuation, ddm, graham, ps_valuation

router = APIRouter()

_redis = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"), decode_responses=True)
CACHE_TTL = int(os.getenv("REDIS_TTL_SECONDS", 86400))


# ── Helpers ──────────────────────────────────────────────────────────────────

def _cache_key(ticker: str) -> str:
    return f"valuation:{ticker.upper()}"


def _run_all_methods(data: dict, wacc: float) -> dict:
    price = data["current_price"]
    results = {}

    def _wrap(result):
        if result is None:
            return None
        return {**result, "upside": compute_upside(result.get("fair_value"), price)}

    results["dcf"] = _wrap(dcf.calculate(data, wacc))
    results["pe_trailing"] = _wrap(pe_valuation.calculate_pe(data))
    results["pe_forward"] = _wrap(pe_valuation.calculate_pe_forward(data))
    results["peg"] = _wrap(pe_valuation.calculate_peg(data))
    results["ev_ebitda"] = _wrap(ev_ebitda.calculate(data))
    results["pb"] = _wrap(pb_valuation.calculate(data))
    results["ddm"] = _wrap(ddm.calculate(data))
    results["graham"] = _wrap(graham.calculate(data))
    results["ps"] = _wrap(ps_valuation.calculate(data))
    return results


def _build_response(data: dict, methods: dict, composite: dict, verdict: str, db_id: int | None) -> dict:
    return {
        "id": db_id,
        "ticker": data["ticker"],
        "company_name": data["name"],
        "sector": data.get("sector"),
        "current_price": data["current_price"],
        "currency": "USD",
        "methods": methods,
        "composite": composite,
        "verdict": verdict,
        "calculated_at": datetime.now(timezone.utc).isoformat(),
    }


# ── Routes ────────────────────────────────────────────────────────────────────

@router.post("/valuation/{ticker}", response_model=schemas.ValuationResponse)
def run_valuation(ticker: str, db: Session = Depends(get_db)):
    ticker = ticker.upper()

    try:
        data = data_fetcher.get_financial_data(ticker)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Data fetch error: {exc}")

    wacc = calculate_wacc(data)

    try:
        methods = _run_all_methods(data, wacc)
        composite, verdict = build_composite(methods, data["current_price"])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    result = _build_response(data, methods, composite, verdict, None)

    db_obj = crud.save_valuation(db, result)
    result["id"] = db_obj.id

    # Cache in Redis
    _redis.setex(_cache_key(ticker), CACHE_TTL, json.dumps(result, default=str))

    return result


@router.get("/valuation/{ticker}", response_model=schemas.ValuationResponse)
def get_valuation(ticker: str, db: Session = Depends(get_db)):
    ticker = ticker.upper()

    # 1. Redis cache
    cached = _redis.get(_cache_key(ticker))
    if cached:
        return json.loads(cached)

    # 2. Database
    db_obj = crud.get_latest_valuation(db, ticker)
    if db_obj:
        return {
            "id": db_obj.id,
            "ticker": db_obj.ticker,
            "company_name": db_obj.company_name,
            "sector": db_obj.sector,
            "current_price": db_obj.current_price,
            "currency": "USD",
            "methods": db_obj.methods,
            "composite": db_obj.composite,
            "verdict": db_obj.verdict,
            "calculated_at": db_obj.calculated_at,
        }

    raise HTTPException(status_code=404, detail=f"No valuation found for {ticker}. Use POST to calculate.")


@router.get("/valuation", response_model=list[schemas.ValuationListItem])
def list_valuations(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    rows = crud.get_all_valuations(db, skip=skip, limit=limit)
    result = []
    for row in rows:
        composite_base = row.composite.get("base") if row.composite else None
        result.append({
            "id": row.id,
            "ticker": row.ticker,
            "company_name": row.company_name,
            "sector": row.sector,
            "current_price": row.current_price,
            "verdict": row.verdict,
            "composite_base": composite_base,
            "calculated_at": row.calculated_at,
        })
    return result
