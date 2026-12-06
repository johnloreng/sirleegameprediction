# sirleegameprediction ⚽📊

> **SirLee Game Prediction — Football Fixtures, Match Analytics & Predictions**

SirLee Game Prediction is a mobile-first football analytics Progressive Web App (PWA). This repository is evolving from a static JavaScript application into a full platform with a FastAPI backend, PostgreSQL persistence, provider-backed football data, testable statistical predictions, verified results history and VIP subscriptions.

## Product identity

The existing product design is intentionally retained:

- Deep obsidian background: #07090E
- Neon emerald accent: #00FF87
- Gold highlight: #F59E0B
- Mobile-first match cards, responsive navigation and installable PWA experience

## Current architecture

- **Frontend:** existing HTML, CSS and JavaScript PWA at the repository root.
- **Backend:** FastAPI under backend/.
- **Database:** PostgreSQL (configured through environment variables).
- **Football data:** football-data.org API v4 server-side adapter and read endpoints are being introduced in Phase 2.
- **Testing:** pytest and Ruff; GitHub Actions runs backend quality checks.

The API foundation exposes /health and /ready. The Phase 2 branch adds /api/v1/competitions and /api/v1/matches. Database persistence/scheduled sync, frontend cutover, authentication, prediction modelling, result settlement, VIP subscriptions and payments are not yet complete.

## Run the frontend

    python3 -m http.server 3000

Open http://localhost:3000.

## Run the FastAPI backend

Use Python 3.11+:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    cp .env.example .env
    uvicorn backend.app.main:app --reload --port 8000

Set DATABASE_URL and FOOTBALL_DATA_API_TOKEN in .env. Keep the provider token private; it is used only by the backend. The example file contains a placeholder, not a working credential.

- Liveness: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/ready
- Development API docs: http://127.0.0.1:8000/docs
- Competitions: http://127.0.0.1:8000/api/v1/competitions
- Matches: http://127.0.0.1:8000/api/v1/matches

## Tests and lint

    pytest -q
    ruff check backend tests

## Data integrity and transparency

- No prediction accuracy, VIP win rate or banker success rate is guaranteed.
- Historical performance must be calculated only from predictions saved before kickoff and results reconciled against an authoritative source.
- Randomly generated team ranks, xG and match statistics are not valid football data and are not used as factual values.
- Local sample records are not independently verified results.
- football-data.org competition coverage depends on the authenticated account and its plan. The platform will display supported coverage rather than claiming every global competition is available.
- SirLee Game Prediction provides analysis and information; it does not place bets or guarantee outcomes.

## Security

Never commit .env, API tokens, payment credentials, private keys or production database URLs. Provider and payment credentials belong in backend deployment secrets. Authenticated and VIP API responses must not be cached by the service worker.

## Implementation documentation

- [Baseline audit](docs/BASELINE_AUDIT.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Phase 2 football data integration](docs/PHASE_2_FOOTBALL_DATA.md)
