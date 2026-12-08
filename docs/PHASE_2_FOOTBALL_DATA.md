# Phase 2 — Football Data Integration

## First increment: provider adapter and read API

This increment adds a server-only football-data.org API v4 client and provider-neutral read endpoints:

- GET /api/v1/competitions
- GET /api/v1/matches?dateFrom=YYYY-MM-DD&dateTo=YYYY-MM-DD&competitions=PL&status=SCHEDULED

The provider token is read from FOOTBALL_DATA_API_TOKEN by backend settings and sent only in the X-Auth-Token request header from the API server. It must never be placed in frontend JavaScript, local storage, query strings, logs, or committed files.

The API maps upstream camelCase objects into a stable SirLee response schema. Missing scores remain null; they are not replaced with invented values. Provider access/plan errors, rate limits, timeouts and malformed responses are translated into safe API errors.

## Configuration

Add the token to the local, ignored .env file:

    FOOTBALL_DATA_API_TOKEN=replace_with_your_private_token
    FOOTBALL_DATA_BASE_URL=https://api.football-data.org/v4
    FOOTBALL_DATA_TIMEOUT_SECONDS=10

Do not paste a real token into GitHub, chat, source files, screenshots or browser code. For deployment, add it to the backend host's secret/environment-variable settings.

## Current limitations

- This first increment reads live provider data but does not yet persist competitions, teams or matches in PostgreSQL.
- It does not run scheduled sync jobs or provide stale-cache fallback yet.
- Competition visibility is determined by the authenticated provider account and its plan. Do not infer global coverage from the API response.
- The frontend is not switched over until backend tests and a credentialed smoke test pass.

## Local verification

    pytest -q
    ruff check backend tests
    uvicorn backend.app.main:app --reload --port 8000

Then visit /docs in development and call the competitions/matches endpoints. If no token is configured, these endpoints return HTTP 503 without attempting an upstream request.
