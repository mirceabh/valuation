from sqlalchemy.orm import Session
from db import models


def save_valuation(db: Session, result: dict) -> models.ValuationResult:
    db_obj = models.ValuationResult(
        ticker=result["ticker"],
        company_name=result["company_name"],
        sector=result.get("sector"),
        current_price=result["current_price"],
        methods=result["methods"],
        composite=result["composite"],
        verdict=result["verdict"],
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def get_latest_valuation(db: Session, ticker: str) -> models.ValuationResult | None:
    return (
        db.query(models.ValuationResult)
        .filter(models.ValuationResult.ticker == ticker.upper())
        .order_by(models.ValuationResult.calculated_at.desc())
        .first()
    )


def get_all_valuations(db: Session, skip: int = 0, limit: int = 50):
    return (
        db.query(models.ValuationResult)
        .order_by(models.ValuationResult.calculated_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
