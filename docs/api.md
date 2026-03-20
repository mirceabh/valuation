# API Reference

Base URL: `http://localhost:8000`

Interactive docs (Swagger UI): http://localhost:8000/docs

---

## Endpoints

### POST /api/valuation/{ticker}

Runs a full valuation for the given ticker. Fetches fresh data from yfinance, computes all applicable methods, saves to DB, and returns the result.

**Path parameter:** `ticker` — NYSE/NASDAQ symbol (e.g. `AAPL`, `MSFT`)

**Response:**

```json
{
  "id": 1,
  "ticker": "AAPL",
  "company_name": "Apple Inc.",
  "sector": "Technology",
  "current_price": 185.50,
  "currency": "USD",
  "methods": {
    "dcf":         { "fair_value": 172.30, "upside": -7.1, "details": { "wacc": 0.089, "growth_rate": 0.06 } },
    "pe_trailing": { "fair_value": 195.00, "upside": 5.1,  "details": { "eps_ttm": 6.43, "sector_pe": 30.3 } },
    "pe_forward":  { "fair_value": 210.00, "upside": 13.2, "details": { "eps_forward": 7.10 } },
    "peg":         { "fair_value": 168.00, "upside": -9.4, "details": { "peg_ratio": 2.1 } },
    "ev_ebitda":   { "fair_value": 180.00, "upside": -3.0, "details": { "ebitda": 123000000000 } },
    "pb":          { "fair_value": null,   "upside": null, "details": null },
    "ddm":         { "fair_value": 160.00, "upside": -13.7,"details": { "dividend": 0.96, "growth": 0.05 } },
    "graham":      { "fair_value": 145.00, "upside": -21.8,"details": { "graham_number": 145.0 } },
    "ps":          { "fair_value": 190.00, "upside": 2.4,  "details": { "revenue_per_share": 25.1 } }
  },
  "composite": {
    "low": 158.00,
    "base": 175.00,
    "high": 195.00,
    "margin_of_safety_price": 131.25
  },
  "verdict": "FAIRLY VALUED",
  "calculated_at": "2026-03-21T10:00:00Z"
}
```

**Verdict logic:**

| Verdict | Condition |
|---------|-----------|
| `UNDERVALUED` | Current price < 85% of composite base |
| `FAIRLY VALUED` | Current price between 85% and 115% of composite base |
| `OVERVALUED` | Current price > 115% of composite base |

---

### GET /api/valuation/{ticker}

Returns the most recent cached valuation for the ticker (from PostgreSQL).
Returns `404` if no valuation has been run yet.

---

### GET /api/valuation/history

Returns a list of all past valuations, ordered by date descending.

**Response:**

```json
[
  {
    "id": 1,
    "ticker": "AAPL",
    "company_name": "Apple Inc.",
    "sector": "Technology",
    "current_price": 185.50,
    "verdict": "FAIRLY VALUED",
    "composite_base": 175.00,
    "calculated_at": "2026-03-21T10:00:00Z"
  }
]
```

---

### GET /api/company/{ticker}

Returns company profile and key financial metrics without running a full valuation.

---

### GET /health

Health check endpoint. Returns `{ "status": "ok" }` when the backend is running.

---

## Error responses

| Status | Meaning |
|--------|---------|
| `404` | Ticker not found or no data available |
| `422` | Invalid ticker format |
| `500` | Data fetch failed or calculation error |
