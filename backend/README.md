# SirLee Game Prediction API

FastAPI backend for the SirLee Game Prediction PWA.

## Requirements
- Python 3.11 or newer (CI currently tests Python 3.12)
- PostgreSQL 14+ for database-backed readiness
- pip

## Local setup

From the repository root:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    cp .env.example .env

Configure DATABASE_URL and FOOTBALL_DATA_API_TOKEN in the ignored .env file. The token must remain private and must never be added to frontend JavaScript or committed to Git.

Example provider settings (use your own private token locally):

    FOOTBALL_DATA_API_TOKEN=replace_with_your_private_token
    FOOTBALL_DATA_BASE_URL=https://api.football-data.org/v4
    FOOTBALL_DATA_TIMEOUT_SECONDS=10

Start the API:

    uvicorn backend.app.main:app --reload --port 8000

- Health: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/ready
- Development API docs: http://127.0.0.1:8000/docs
- Competitions: http://127.0.0.1:8000/api/v1/competitions
- Matches: http://127.0.0.1:8000/api/v1/matches

## Football data API

The API uses a server-side football-data.org v4 client. Its token is sent in the X-Auth-Token header only by the backend. The public API currently exposes read-only competition and match endpoints. Provider account permissions determine the returned competition coverage.

See [Phase 2 integration notes](../docs/PHASE_2_FOOTBALL_DATA.md) for filters, error handling and current limitations.

## Tests and lint

    pytest -q
    ruff check backend tests

Tests use mocked provider responses and do not require a live token. Never commit .env, real credentials or database passwords.

## Database migrations

After setting DATABASE_URL, apply migrations with:

    alembic upgrade head

After adding a SQLAlchemy model, generate a migration with:

    alembic revision --autogenerate -m "describe change"

Review every generated migration before applying it.
