# CLAUDE.md — Valuation App

## Context proiect

Aplicatie web pentru calculul evaluarii companiilor listate pe bursa din SUA (NYSE/NASDAQ), folosind mai multe metode de evaluare fundamentala. Rezultatele sunt agregate intr-un scor compozit cu verdict final.

## Stack tehnic

| Layer | Tehnologie |
|---|---|
| Frontend | Angular 17 (NgModule), Angular Material, TypeScript |
| Backend | FastAPI (Python 3.12) |
| Database | PostgreSQL 16 |
| Cache | Redis 7 |
| Orchestrare | Docker Compose |

## Arhitectura

```
valuation/
├── docker-compose.yml          # orchestreaza toate serviciile
├── .env.example                # variabile de mediu (copiaza in .env)
├── README.md
├── CLAUDE.md
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                 # FastAPI app, CORS, lifespan
│   ├── api/routes/
│   │   ├── valuation.py        # POST /api/valuation/{ticker}, GET /api/valuation/history
│   │   ├── company.py          # GET /api/company/{ticker}
│   │   └── health.py           # GET /health
│   ├── db/
│   │   ├── database.py         # SQLAlchemy engine (PostgreSQL)
│   │   ├── models.py           # ORM: ValuationResult
│   │   ├── schemas.py          # Pydantic schemas pentru API
│   │   └── crud.py             # operatii DB
│   ├── services/
│   │   ├── data_fetcher.py     # wrapper yfinance → dict cu date financiare
│   │   ├── wacc.py             # calcul WACC (CAPM)
│   │   └── composite.py        # agregate toate metodele → scor compozit
│   └── models/                 # fiecare fisier = o metoda de evaluare
│       ├── dcf.py              # Discounted Cash Flow
│       ├── pe_valuation.py     # P/E si PEG Ratio
│       ├── ev_ebitda.py        # EV/EBITDA
│       ├── pb_valuation.py     # Price-to-Book
│       ├── ddm.py              # Dividend Discount Model
│       ├── graham.py           # Graham Number + Graham Formula
│       └── ps_valuation.py     # Price-to-Sales
└── frontend/
    ├── Dockerfile              # multi-stage: build Angular → nginx
    ├── nginx.conf              # SPA routing + proxy /api → backend:8000
    ├── proxy.conf.json         # proxy pentru ng serve (dev local)
    ├── package.json            # Angular 17 + Angular Material
    ├── angular.json
    ├── tsconfig.json / tsconfig.app.json
    └── src/
        ├── index.html
        ├── main.ts
        ├── styles.scss         # Angular Material dark theme
        ├── environments/
        │   ├── environment.ts      # apiUrl: 'http://localhost:8000'
        │   └── environment.prod.ts # apiUrl: '' (nginx proxy)
        └── app/
            ├── app.module.ts
            ├── app-routing.module.ts
            ├── app.component.*
            ├── core/
            │   ├── models/
            │   │   ├── valuation.model.ts
            │   │   └── company.model.ts
            │   ├── services/
            │   │   └── valuation.service.ts
            │   └── interceptors/
            │       └── api.interceptor.ts
            ├── features/
            │   ├── home/           # pagina principala cu search bar
            │   ├── valuation/      # rezultate evaluare + method-card/
            │   └── history/        # istoric evaluari
            └── shared/
                ├── composite-score/  # componenta scor compozit
                ├── metric-table/     # tabel metrici financiare (LIPSA - de creat)
                └── shared.module.ts
```

## Metode de evaluare implementate

### 1. DCF — Discounted Cash Flow (`models/dcf.py`)
- Sursa date: FCF istoric din `ticker.cashflow` (yfinance)
- Calcul: proiectie 10 ani FCF cu rata de crestere istorica, terminal value la 2.5%, discount cu WACC
- Aplicabil: companii cu FCF pozitiv

### 2. P/E Valuation (`models/pe_valuation.py`)
- Metoda 1: `EPS_TTM × sector_median_PE`
- Metoda 2: PEG Ratio — `EPS × growth_rate × 15`
- Aplicabil: companii profitabile (EPS > 0)

### 3. EV/EBITDA (`models/ev_ebitda.py`)
- `fair_value = (EBITDA × sector_median_EV_EBITDA - net_debt) / shares`
- Aplicabil: companii cu EBITDA pozitiv

### 4. Price-to-Book (`models/pb_valuation.py`)
- `fair_value = book_value_per_share × sector_median_PB`
- Util pentru banci si companii cu active tangibile mari

### 5. DDM — Dividend Discount Model (`models/ddm.py`)
- Gordon Growth: `D1 / (ke - g)` unde ke = WACC, g = rata crestere dividende
- Aplicabil: companii cu dividende stabile (payout_ratio > 0.2)

### 6. Graham Number + Formula (`models/graham.py`)
- Graham Number: `sqrt(22.5 × EPS × book_value_per_share)`
- Graham Formula: `EPS × (8.5 + 2g) × 4.4 / AAA_bond_yield`
- Conservator, util ca floor valuation

### 7. P/S Valuation (`models/ps_valuation.py`)
- `fair_value = revenue_per_share × sector_median_PS`
- Util pentru companii growth fara profit

## Scor compozit (`services/composite.py`)
- Agregare: median din toate valorile valide
- Low = percentila 20, Base = median, High = percentila 80
- Margin of Safety Price = Base × 0.75
- Verdict: UNDERVALUED (<85% din base), FAIRLY VALUED (85-115%), OVERVALUED (>115%)

## WACC (`services/wacc.py`)
- Cost of Equity: CAPM = Rf + β × ERP (Rf=4.5%, ERP=5.5%)
- Cost of Debt: Rf + 1.5% spread, ajustat cu (1 - tax_rate=21%)
- Clamp: 5% - 20%

## Sursa date (`services/data_fetcher.py`)
- **Primara**: `yfinance` (fara API key)
- **Optionala**: FMP, Alpha Vantage (via `.env`)
- Cache Redis cu TTL 24h

## State curent

### COMPLETAT ✅
- Toate fisierele backend (Python)
- Toate fisierele frontend (Angular) cu exceptia metric-table
- docker-compose.yml, .env.example, nginx.conf

### LIPSA / DE FINALIZAT ⏳
1. `frontend/src/app/shared/metric-table/` — componentele HTML/TS/SCSS lipsesc
2. Verificare ca toate import-urile din `shared.module.ts` sunt corecte
3. Verificare `angular.json` — output path pentru Docker build
4. Test build Docker (`docker compose build`)
5. Test `docker compose up` si verificare flux complet

## Comenzi utile

```bash
# Pornire completa
docker compose up --build

# Dev backend
cd backend && uvicorn main:app --reload

# Dev frontend
cd frontend && npm install && npm start

# Accesare
# Frontend: http://localhost:4200
# Backend API: http://localhost:8000
# Swagger docs: http://localhost:8000/docs

# DB direct
docker compose exec db psql -U valuation -d valuation
```

## Variabile de mediu
Copiaza `.env.example` in `.env` si seteaza:
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` — default: `valuation`
- `FMP_API_KEY`, `ALPHA_VANTAGE_API_KEY` — optionale
- `REDIS_TTL_SECONDS` — default: 86400 (24h)
- `BACKEND_CORS_ORIGINS` — default: `http://localhost:4200`
