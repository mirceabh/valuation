# Configuration

All configuration is done via environment variables. Copy `.env.example` to `.env` and edit as needed.

```bash
cp .env.example .env
```

---

## Variables

### Database

| Variable | Default | Description |
|----------|---------|-------------|
| `POSTGRES_USER` | `valuation` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `valuation` | PostgreSQL password |
| `POSTGRES_DB` | `valuation` | Database name |

### Cache

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_TTL_SECONDS` | `86400` | Cache TTL in seconds (24h) |

### Backend

| Variable | Default | Description |
|----------|---------|-------------|
| `BACKEND_CORS_ORIGINS` | `http://localhost:4200` | Allowed CORS origins |

### API Keys (optional)

| Variable | Description |
|----------|-------------|
| `FMP_API_KEY` | Financial Modeling Prep — fundamentals, ratios, estimates. Free tier: 250 req/day |
| `ALPHA_VANTAGE_API_KEY` | Alpha Vantage — fundamentals, prices. Free tier: 25 req/day |

If no API keys are set, the application falls back to **yfinance** (no key required, unofficial).

---

## Data sources priority

1. **Financial Modeling Prep** (if `FMP_API_KEY` is set)
2. **Alpha Vantage** (if `ALPHA_VANTAGE_API_KEY` is set)
3. **yfinance** (always available, no key needed)

---

## Getting free API keys

- FMP: https://financialmodelingprep.com/developer/docs — register and copy the key from the dashboard
- Alpha Vantage: https://www.alphavantage.co/support/#api-key — instant free key via the form
