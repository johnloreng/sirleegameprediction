# SirLee Game Prediction API

FastAPI backend foundation. The existing root-level JavaScript PWA remains the frontend.

## Requirements

- Python 3.11+
- PostgreSQL 15+ for local development
- pip

## Local setup

From the repository root:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
cp .env.example .env
```

Update `DATABASE_URL` in `.env` for your local PostgreSQL user/database. Keep `.env` private; it is ignored by Git.

Create the local database, then run:

```bash
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

- Liveness: http://127.0.0.1:8000/api/v1/health
- Readiness (includes a database connectivity check): http://127.0.0.1:8000/api/v1/ready
- OpenAPI docs (development only): http://127.0.0.1:8000/docs

## Tests and quality checks

```bash
pytest -q
ruff check .
ruff format --check .
```

Tests use an isolated in-memory SQLite database and do not require a running PostgreSQL server or live third-party API.

## Configuration

See `.env.example`. Production secrets must be configured in the hosting provider's secret manager. Never put credentials in frontend JavaScript, source control, test fixtures or logs.

## Current scope

This increment provides application configuration, a database session, health/readiness routes, CORS allowlisting, Alembic scaffolding and CI tests. Football-data.org integration, user accounts, prediction models, subscriptions and payment processing are deliberately not implemented in this foundation phase.
