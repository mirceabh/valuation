# Local Development (without Docker)

Use this setup when you want faster iteration — hot reload for both frontend and backend.

---

## Backend (FastAPI)

### Requirements

- Python 3.12+
- PostgreSQL 16 running locally (or via `docker compose up db redis`)

### Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment variables
cp ../.env.example ../.env
```

### Start only DB and Redis via Docker

```bash
# From project root
docker compose up db redis -d
```

### Run backend

```bash
cd backend
uvicorn main:app --reload
```

Backend available at http://localhost:8000. Swagger docs at http://localhost:8000/docs.

---

## Frontend (Angular)

### Requirements

- Node.js 20.x LTS (see [prerequisites.md](prerequisites.md))

### Setup

```bash
cd frontend
npm install
```

### Run

```bash
npm start
```

Frontend available at http://localhost:4200.

The `proxy.conf.json` file is configured to forward `/api` requests to `http://localhost:8000`,
so the Angular dev server talks directly to the local FastAPI instance.

### Build (production)

```bash
npm run build
```

Output is placed in `dist/frontend/browser/` — this is what the Docker nginx stage serves.

---

## Database access

```bash
# Via Docker (if using docker compose for DB)
docker compose exec db psql -U valuation -d valuation

# Direct psql (if PostgreSQL is installed locally)
psql -U valuation -d valuation
```

---

## Running both at the same time

| Terminal | Command |
|----------|---------|
| 1 | `docker compose up db redis -d` |
| 2 | `cd backend && uvicorn main:app --reload` |
| 3 | `cd frontend && npm start` |
