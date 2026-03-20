# Getting Started

## Quick start (Docker)

This is the recommended way to run the application. All services start with a single command.

```bash
git clone <repo-url>
cd valuation

# Copy environment file and configure API keys (optional)
cp .env.example .env

# Build and start all services
docker compose up --build
```

Open your browser at http://localhost:4200.

### Services started

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:4200 | Angular SPA |
| Backend API | http://localhost:8000 | FastAPI |
| Swagger docs | http://localhost:8000/docs | Interactive API docs |
| PostgreSQL | localhost:5432 | Database (internal) |
| Redis | localhost:6379 | Cache (internal) |

---

## Stopping the application

```bash
docker compose down
```

To also remove the database volume (all stored valuations will be lost):

```bash
docker compose down -v
```

---

## Rebuilding after code changes

```bash
# Rebuild a single service
docker compose up --build backend
docker compose up --build frontend

# Rebuild everything
docker compose up --build
```

---

## Viewing logs

```bash
# All services
docker compose logs -f

# Single service
docker compose logs -f backend
docker compose logs -f frontend
```
