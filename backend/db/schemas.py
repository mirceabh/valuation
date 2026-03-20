from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class MethodResult(BaseModel):
    fair_value: Optional[float] = None
    upside: Optional[float] = None      # % vs current price (negative = overvalued)
    details: Optional[dict] = None


class CompositeResult(BaseModel):
    low: float
    base: float
    high: float
    margin_of_safety_price: float


class ValuationResponse(BaseModel):
    id: Optional[int] = None
    ticker: str
    company_name: str
    sector: Optional[str] = None
    current_price: float
    currency: str = "USD"
    methods: dict[str, Optional[dict]]
    composite: CompositeResult
    verdict: str
    calculated_at: datetime

    class Config:
        from_attributes = True


class ValuationListItem(BaseModel):
    id: int
    ticker: str
    company_name: str
    sector: Optional[str] = None
    current_price: float
    verdict: str
    composite_base: Optional[float] = None
    calculated_at: datetime

    class Config:
        from_attributes = True


class CompanyInfo(BaseModel):
    ticker: str
    name: str
    sector: str
    industry: str
    current_price: float
    market_cap: float
    beta: float
    eps_ttm: float
    pe_ratio: Optional[float] = None
    forward_pe: Optional[float] = None
    dividend_yield: Optional[float] = None
    shares_outstanding: float
