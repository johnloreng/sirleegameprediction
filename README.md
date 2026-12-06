# sirleegameprediction ⚽📊

> Football data, match analysis and prediction research — presented in the SirLee dark-mode PWA.

**Brand identity:** obsidian background `#07090E`, neon emerald `#00FF87`, and gold `#F59E0B`. The existing mobile-first PWA, icons, navigation and visual style are being preserved as the platform is upgraded.

> **Data integrity notice:** The current browser application contains legacy sample fixtures and prediction records. They are not an independently verified historical dataset. Unsupported prediction probabilities and accuracy claims have been disabled while the verified data pipeline and statistical model are developed. Do not rely on legacy records as proof of performance.

## Project status

- [x] Existing JavaScript PWA retained as the frontend.
- [x] Phase 0: disclose unverified legacy data; remove random fallback xG/rank values; disable heuristic prediction percentages; stop presenting local archive figures as verified; exclude API responses from service-worker caching.
- [x] Phase 1 foundation: FastAPI app, versioned health/readiness routes, PostgreSQL SQLAlchemy setup, Alembic scaffolding, isolated tests, environment template and GitHub Actions CI.
- [ ] Phase 2: football-data.org API v4 integration and competition/fixture synchronisation.
- [ ] Phase 3: account registration, authentication, roles and security hardening.
- [ ] Phase 4: validated statistical prediction model and backtesting.
- [ ] Phase 5: immutable prediction ledger and independently reproducible results.
- [ ] Phase 6: VIP plans, subscriptions and payment gateway.
- [ ] Phase 7: production deployment, monitoring, backups and launch review.

See [the full implementation plan](docs/IMPLEMENTATION_PLAN.md) and [Phase 0–1 checklist](docs/phase-0-1-checklist.md).

## Frontend: run locally

The existing PWA remains at the repository root. From the repository root, run:

```bash
python3 -m http.server 3000
```

Open http://localhost:3000.

## Backend: FastAPI

Backend code and setup instructions are in [backend/README.md](backend/README.md).

Quick start (from the repository root):

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Set DATABASE_URL to your local PostgreSQL database in backend/.env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

Health endpoints:

- `GET /api/v1/health` — process liveness.
- `GET /api/v1/ready` — database readiness.

Interactive API docs are available at `/docs` in development only.

Run backend checks from the `backend/` directory:

```bash
ruff check .
ruff format --check .
pytest -q
```

The test suite uses an isolated in-memory SQLite database; no live football provider or payment account is required for unit tests.

## Security baseline

- Keep API tokens, database credentials and signing secrets in backend environment variables or the hosting provider's secret manager.
- Never place private credentials in browser JavaScript or commit real `.env` files.
- The API allows only explicitly configured frontend origins.
- Service-worker caching excludes `/api/` and only caches eligible static external assets.
- Production authentication, authorisation, rate limiting, payment verification and audit logging are later implementation phases; this foundation is not yet production-ready.

## Football data provider

The selected primary provider is [football-data.org](https://www.football-data.org/), using API v4 from the backend. Competition coverage depends on the provider plan and must be confirmed before any league or tournament is advertised as supported. No API token is currently required in the frontend, and no provider integration is claimed as complete in this phase.

## Product principles

- No guaranteed wins or fabricated accuracy.
- No random or invented xG, standings, odds or results.
- Preserve prediction snapshots and evaluate performance only from auditable, settled records.
- VIP selections are analysis, not guarantees; the platform does not accept or place bets.
- Deliver in small, reviewable increments with automated tests.

