"""
Company info endpoint — lightweight profile without running a full valuation.

GET /api/company/{ticker}
"""

from fastapi import APIRouter, HTTPException
from services import data_fetcher
from db.schemas import CompanyInfo

router = APIRouter()


@router.get("/company/{ticker}", response_model=CompanyInfo)
def get_company(ticker: str):
    try:
        data = data_fetcher.get_financial_data(ticker.upper())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Data fetch error: {exc}")

    eps = data.get("eps_ttm", 0)
    price = data["current_price"]
    eps_fwd = data.get("eps_forward", 0)

    return {
        "ticker": data["ticker"],
        "name": data["name"],
        "sector": data.get("sector", "Unknown"),
        "industry": data.get("industry", "Unknown"),
        "current_price": price,
        "market_cap": data.get("market_cap", 0),
        "beta": data.get("beta", 1.0),
        "eps_ttm": eps,
        "pe_ratio": round(price / eps, 1) if eps and eps > 0 else None,
        "forward_pe": round(price / eps_fwd, 1) if eps_fwd and eps_fwd > 0 else None,
        "dividend_yield": data.get("dividend_yield"),
        "shares_outstanding": data.get("shares_outstanding", 0),
    }
