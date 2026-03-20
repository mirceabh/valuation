# Architecture

## Overview

```
┌─────────────────────────────────────────────────┐
│                    Browser                       │
└──────────────────────┬──────────────────────────┘
                       │ HTTP
┌──────────────────────▼──────────────────────────┐
│           Frontend  (Angular SPA + TypeScript)   │
│                  port 4200                       │
└──────────────────────┬──────────────────────────┘
                       │ REST API  /api/*
┌──────────────────────▼──────────────────────────┐
│            Backend  (FastAPI / Python)           │
│                  port 8000                       │
└────────┬─────────────┬──────────────────────────┘
         │             │
┌────────▼───┐  ┌──────▼──────┐
│ PostgreSQL │  │    Redis    │
│  port 5432 │  │  port 6379  │
└────────────┘  └─────────────┘
```

In production (Docker), nginx serves the Angular SPA on port 4200 and proxies `/api/*` to the backend on port 8000. The frontend never talks to the database directly.

---

## Services

| Service | Image | Role |
|---------|-------|------|
| `frontend` | node:20-alpine → nginx:alpine | Angular SPA, built and served via nginx |
| `backend` | python:3.12-slim | FastAPI valuation engine |
| `db` | postgres:16-alpine | Stores valuation results |
| `redis` | redis:7-alpine | Caches yfinance API responses (TTL: 24h) |

---

## Project structure

```
valuation/
├── docker-compose.yml
├── .env.example
├── docs/                        ← this documentation
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                  # FastAPI entry point, CORS, lifespan
│   ├── api/routes/
│   │   ├── valuation.py         # POST /api/valuation/{ticker}
│   │   ├── company.py           # GET  /api/company/{ticker}
│   │   └── health.py            # GET  /health
│   ├── models/                  # One file per valuation method
│   │   ├── dcf.py
│   │   ├── pe_valuation.py
│   │   ├── ev_ebitda.py
│   │   ├── pb_valuation.py
│   │   ├── ddm.py
│   │   ├── graham.py
│   │   └── ps_valuation.py
│   ├── services/
│   │   ├── data_fetcher.py      # yfinance wrapper → financial data dict
│   │   ├── wacc.py              # WACC / CAPM calculator
│   │   └── composite.py        # Aggregates all methods into a score
│   └── db/
│       ├── database.py          # SQLAlchemy engine
│       ├── models.py            # ORM: ValuationResult
│       ├── schemas.py           # Pydantic schemas
│       └── crud.py              # DB operations
└── frontend/
    ├── Dockerfile               # Multi-stage: build Angular → nginx
    ├── nginx.conf               # SPA routing + proxy /api → backend:8000
    ├── proxy.conf.json          # Dev server proxy (ng serve)
    ├── angular.json
    ├── package.json
    └── src/app/
        ├── core/
        │   ├── models/          # TypeScript interfaces
        │   ├── services/        # HTTP calls to backend
        │   └── interceptors/    # Base URL, error handling
        ├── features/
        │   ├── home/            # Ticker search page
        │   ├── valuation/       # Results dashboard + method-card
        │   └── history/         # Past valuations list
        └── shared/
            ├── composite-score/ # Low/Base/High gauge component
            └── metric-table/    # Reusable key-value table component
```

---

## Data flow

1. User enters a ticker (e.g. `AAPL`) in the Angular frontend.
2. Frontend sends `POST /api/valuation/AAPL` to the backend.
3. Backend checks Redis cache. On miss, fetches financial data from yfinance.
4. Each valuation model (`dcf.py`, `pe_valuation.py`, …) computes a fair value independently.
5. `composite.py` aggregates valid results into a Low/Base/High range and a verdict.
6. Result is saved to PostgreSQL and returned to the frontend.
7. Frontend renders the composite score and individual method cards.

---

## Caching

- Redis caches raw yfinance responses with a TTL of 24 hours (configurable via `REDIS_TTL_SECONDS`).
- PostgreSQL stores final valuation results for the history page.
