# SirLee Game Prediction API

FastAPI backend foundation for the existing SirLee Game Prediction PWA.

## Requirements
- Python 3.11 or newer (CI currently tests Python 3.12)
- PostgreSQL 14+ for database-backed readiness
- pip

## Local setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` in `.env`, for example:

```dotenv
DATABASE_URL=postgresql+psycopg://sirlee:change-me@localhost:5432/sirlee_prediction
```

Start the API:

```bash
uvicorn backend.app.main:app --reload --port 8000
```

- Health: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/ready
- Development API docs: http://127.0.0.1:8000/docs

`/health` confirms the process is running. `/ready` checks PostgreSQL and returns HTTP 503 if the database is missing or unreachable.

## Tests and lint

```bash
pytest -q
ruff check backend tests
```

Tests require no live football-data.org token or payment credentials. Provider and payment integrations are later phases.

Never commit `.env`, real credentials or database passwords.

## Database migrations

After setting `DATABASE_URL`, apply migrations with:

```bash
alembic upgrade head
```

After adding a SQLAlchemy model, generate a migration with:

```bash
alembic revision --autogenerate -m "describe change"
```

Review every generated migration before applying it.
