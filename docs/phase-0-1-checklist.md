# Phase 0–1 Delivery Checklist

## Phase 0 — baseline and data integrity

- [x] Preserve the existing static PWA, brand palette, icons and navigation.
- [x] Remove random fallback team rankings and expected-goals values from live API mapping.
- [x] Disable the legacy heuristic generator's unsupported probabilities and confidence claims.
- [x] Stop presenting browser-local legacy archive totals as verified performance.
- [x] Add a visible notice that legacy/sample predictions and archived figures are not verified.
- [x] Keep API responses out of the service-worker cache.

## Phase 1 — backend foundation

- [x] FastAPI application and versioned health routes.
- [x] Environment-based settings and CORS origin allowlist.
- [x] SQLAlchemy PostgreSQL engine/session foundation.
- [x] Alembic migration environment.
- [x] Isolated health/readiness tests.
- [x] Backend README and safe environment template.
- [x] GitHub Actions backend CI workflow.

## Verification still required

The repository changes are committed to the implementation branch. The GitHub connector can inspect and commit files but cannot execute the Python test suite in the GitHub Actions runtime. Confirm the workflow result before merging.

No live API token, production database credentials, payment secrets or deployment changes are included in this increment.
