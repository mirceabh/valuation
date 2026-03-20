from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from db.database import Base


class ValuationResult(Base):
    __tablename__ = "valuations"

    id = Column(Integer, primary_key=True, index=True)
    ticker = Column(String, index=True, nullable=False)
    company_name = Column(String)
    sector = Column(String)
    current_price = Column(Float)
    methods = Column(JSON)   # dict of method_name -> {fair_value, upside, details}
    composite = Column(JSON) # {low, base, high, margin_of_safety_price}
    verdict = Column(String) # UNDERVALUED / FAIRLY VALUED / OVERVALUED
    calculated_at = Column(DateTime(timezone=True), server_default=func.now())
