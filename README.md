# Stock Valuation Calculator

A web application for calculating the intrinsic value of US-listed companies (NYSE/NASDAQ) using multiple fundamental valuation methods. Results are aggregated into a composite score with a final verdict.

---

## Quick Start

```bash
git clone <repo-url>
cd valuation
cp .env.example .env
docker compose up --build
```

Open [http://localhost:4200](http://localhost:4200) in your browser.

---

## Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Angular 17, Angular Material, TypeScript |
| Backend | FastAPI, Python 3.12 |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Orchestration | Docker Compose |

---

## Valuation Methods

DCF · P/E Trailing · P/E Forward · PEG · EV/EBITDA · Price-to-Book · DDM · Graham · Price-to-Sales

All valid results are aggregated into a **Low / Base / High** fair value range with a **UNDERVALUED / FAIRLY VALUED / OVERVALUED** verdict.

---

## Documentation

| | |
|--|--|
| [Prerequisites](docs/prerequisites.md) | System requirements, installing Docker on Windows, installing Node.js 20 |
| [Getting Started](docs/getting-started.md) | Running with Docker, logs, rebuilding services |
| [Development](docs/development.md) | Local dev without Docker (backend + frontend separately) |
| [Architecture](docs/architecture.md) | System design, project structure, data flow |
| [API Reference](docs/api.md) | Endpoints, request/response examples |
| [Valuation Methods](docs/valuation-methods.md) | All methods explained with formulas, WACC, composite score |
| [Configuration](docs/configuration.md) | Environment variables, API keys, data sources |

---

## License

For research and educational purposes only. Not financial advice.
