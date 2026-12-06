# sirleegameprediction ⚽📊

> **SirLee Game Prediction — Football Fixtures, Match Analytics & Predictions**

SirLee Game Prediction is a mobile-first football analytics Progressive Web App (PWA). This repository is evolving from a static JavaScript application into a full platform with a FastAPI backend, PostgreSQL persistence, provider-backed football data, testable statistical predictions, verified results history and VIP subscriptions.

## Product identity

The existing product design is intentionally retained:

- Deep obsidian background: `#07090E`
- Neon emerald accent: `#00FF87`
- Gold highlight: `#F59E0B`
- Mobile-first match cards, responsive navigation and installable PWA experience

## Current architecture

- **Frontend:** existing HTML, CSS and JavaScript PWA at the repository root.
- **Backend foundation:** FastAPI under `backend/`.
- **Database:** PostgreSQL (configured through environment variables).
- **Football data:** football-data.org API v4 is selected for the next integration phase.
- **Testing:** pytest and Ruff; GitHub Actions runs backend quality checks.

The backend foundation currently exposes `/health` and `/ready`. Fixture sync, authentication, prediction modelling, result settlement, VIP subscriptions and payment integration are planned phases and are not yet enabled.

## Repository layout

```text
backend/
  app/
    api/health.py
    core/config.py
    db.py
tests/
  test_health.py
docs/
  BASELINE_AUDIT.md
  IMPLEMENTATION_PLAN.md
css/ js/ icons/
index.html
manifest.json
sw.js
requirements.txt
pyproject.toml
```

## Run the frontend

```bash
python3 -m http.server 3000
```

Open http://localhost:3000.

## Run the FastAPI backend

Use Python 3.11+:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
uvicorn backend.app.main:app --reload --port 8000
```

- Liveness: http://127.0.0.1:8000/health
- Readiness: http://127.0.0.1:8000/ready
- Development API docs: http://127.0.0.1:8000/docs

Set a valid PostgreSQL `DATABASE_URL` in `.env` for readiness to report `ready`. The API intentionally reports HTTP 503 when the database is missing or unavailable.

## Tests and lint

```bash
pytest -q
ruff check backend tests
```

## Data integrity and transparency

- No prediction accuracy, VIP win rate or banker success rate is guaranteed.
- Historical performance must be calculated only from predictions saved before kickoff and results reconciled against an authoritative source.
- Randomly generated team ranks, xG and match statistics are not valid football data and are not used as factual values.
- Local sample records are not independently verified results.
- football-data.org competition coverage depends on its available competitions and account plan. The platform will display supported coverage rather than claiming every global competition is available.
- SirLee Game Prediction provides analysis and information; it does not place bets or guarantee outcomes.

## Security

Never commit `.env`, API tokens, payment credentials, private keys or production database URLs. Provider and payment credentials will be stored server-side in deployment secrets. Authenticated and VIP API responses must not be cached by the service worker.

## Implementation documentation

- [Baseline audit](docs/BASELINE_AUDIT.md)
- [Implementation plan](docs/IMPLEMENTATION_PLAN.md)
