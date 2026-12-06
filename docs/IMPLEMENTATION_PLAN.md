# SirLee Game Prediction — Implementation Plan

**Status:** Approved architecture and phased delivery plan  
**Repository:** `johnloreng/sirleegameprediction`  
**Planning branch:** `planning/fastapi-platform-roadmap`  
**Baseline:** Existing JavaScript PWA; preserve and extend it incrementally.

## 1. Confirmed decisions

| Concern | Decision |
|---|---|
| Backend | Python + FastAPI |
| Primary football data provider | football-data.org API v4 |
| Product scope | Complete platform |
| VIP | Full subscription lifecycle and payment integration |
| Frontend | Retain the existing HTML/CSS/JavaScript PWA initially |
| Database | PostgreSQL |
| Delivery | Small, reviewable changes with automated tests |

## 2. Product principles and non-negotiables

1. Preserve the SirLee Game Prediction name, logo/icon assets, existing layout patterns and visual identity.
2. Keep the current PWA usable while backend capabilities are introduced behind API endpoints.
3. Never expose football-data.org tokens, payment secrets, signing keys or database credentials in browser code.
4. Never fabricate fixtures, scores, xG, odds, team statistics, prediction history or accuracy percentages.
5. Every prediction must be saved with its creation time, kickoff time, model version, source-data snapshot/reference and probabilities before the match starts.
6. Never silently edit or delete a published prediction after kickoff. Corrections must be recorded as auditable revisions.
7. VIP selections are analytical opinions, not guaranteed wins or financial advice. Keep the product's research/entertainment disclaimer and do not accept or place bets.
8. Display provider coverage, last successful sync, stale-data state and unavailable-data messages clearly.
9. Build for the actual coverage and licence limits of the configured football-data.org plan. Do not promise every country, league, cup or World Cup dataset until verified in the live account.
10. Treat every feature as incomplete until its acceptance tests pass.

## 3. Target architecture

### Frontend

Keep the existing static PWA and its design system. Replace direct third-party data calls with requests to the SirLee API. Keep the service worker focused on public static assets and carefully selected public read-only responses; never cache private account, payment, token or admin responses.

### Backend

FastAPI application, organised by domain:

- `app/core`: configuration, logging, security, dependencies and lifecycle
- `app/db`: SQLAlchemy models, sessions and Alembic migrations
- `app/api/v1`: versioned routers
- `app/modules/auth`: registration, login, refresh, password reset and sessions
- `app/modules/users`: profiles and account status
- `app/modules/football_data`: provider client, schemas, mapping and sync jobs
- `app/modules/competitions`: countries, competitions, seasons and coverage
- `app/modules/matches`: fixtures, live status and final scores
- `app/modules/analytics`: form, head-to-head and derived statistics
- `app/modules/predictions`: model inputs, probabilities, publishing and evaluation
- `app/modules/results`: result reconciliation and immutable prediction ledger
- `app/modules/vip`: plans, subscriptions, entitlements and VIP content
- `app/modules/payments`: payment provider adapters, callbacks and reconciliation
- `app/modules/admin`: moderation, audit trail and operational controls
- `app/jobs`: scheduled sync and result verification
- `tests`: unit, integration, security and end-to-end tests

### Infrastructure

- PostgreSQL as the durable source of truth.
- Alembic for schema migrations.
- A background job runner for fixture sync, status refresh, result verification and subscription expiry. Start with a simple scheduler/worker; add Redis-backed queuing only when operationally justified.
- Environment-based configuration and deployment secrets.
- CI to run formatting, linting, type checks and tests on every change.

## 4. Core data model

Initial entities (exact columns and constraints will be designed during migrations):

- `User`: email/phone, password hash, role, active status, timestamps.
- `RefreshSession`: hashed refresh token/session identifier, expiry, revocation.
- `Country`, `Competition`, `Season`: provider identifiers and locally normalised metadata.
- `Team`: provider identifier, canonical name and crest metadata where licensed.
- `Match`: competition/season, home and away teams, kickoff UTC, status, scores, source timestamps.
- `MatchStatistic`: typed statistic, value, source and observed time.
- `Prediction`: match, market, selection, probability, model version, generated time, kickoff snapshot and publication state.
- `PredictionRevision`: append-only correction history with actor, reason and timestamp.
- `PredictionOutcome`: settled market outcome, settlement source and verification time.
- `PredictionEvaluation`: model/market metrics calculated from settled predictions.
- `VipPlan`, `Subscription`, `Entitlement`: plan, status, period, renewal and access rights.
- `PaymentTransaction`, `PaymentWebhookEvent`: provider reference, amount/currency, status, idempotency key and reconciliation data.
- `AuditLog`: security-sensitive and administrative actions.

Use UTC timestamps in storage and convert to the user's local timezone only for display. Use database constraints and unique provider IDs to prevent duplicate fixtures and duplicate payment events.

## 5. Football data integration

### Provider adapter

Create a single football-data.org client on the server. It must:

- Read the API token only from server environment/secrets.
- Set request timeouts, bounded retries and backoff for transient errors.
- Respect provider rate limits and subscription entitlements.
- Handle 401/403, 404, 429 and 5xx responses distinctly.
- Validate and normalise upstream payloads before database writes.
- Record provider sync time and source identifiers.
- Avoid overwriting newer or final data with stale responses.
- Expose a provider-neutral internal schema so a second provider can be added later without rewriting the frontend.

### Competition coverage

Discover competitions and seasons from the provider API, then maintain a coverage table/status. Include domestic leagues, cups, continental tournaments and national-team competitions only when the selected plan actually exposes them. Specifically verify World Cup, qualifiers, playoffs and each requested country/competition against the account's live entitlement before enabling them.

Do not generate fake fallback fixtures or substitute seeded records when the provider is unavailable. Show a clear unavailable/stale state instead.

### Sync lifecycle

1. Discover/refresh competitions and seasons.
2. Sync scheduled fixtures over a bounded date window.
3. Refresh near-live matches at a controlled interval permitted by the provider.
4. Reconcile finished matches and final scores.
5. Store sync metadata and failures for admin visibility.
6. Keep raw provider payloads only when useful and permitted; otherwise store a minimal source snapshot for traceability.

## 6. Prediction and analytics

Implement the prediction engine as a separately testable Python domain service. Do not make an LLM or a random number generator the source of probabilities.

Initial model progression:

1. Baseline: team strength ratings (Elo-style) and home advantage.
2. Goal model: Poisson goal distributions; assess Dixon–Coles adjustment when enough suitable data exists.
3. Feature layer: recent form, home/away performance, head-to-head where meaningful, goals for/against and xG only when the provider supplies reliable xG.
4. Market probabilities: 1X2, double chance, over/under goals, BTTS and correct-score distributions where the input data supports them.
5. Calibration: compare predicted probabilities with actual outcomes using Brier score, log loss and calibration plots.
6. Backtesting: time-ordered train/test splits; never use future information when predicting historical matches.
7. Model governance: version every model and preserve the exact model version used for each published prediction.

Each output should include probability, confidence/data-quality explanation, key factors, model version and generated time. If required data is missing or stale, suppress the prediction or mark it as low-data; do not invent certainty.

## 7. Results verification and transparency

- Persist predictions before kickoff, including market and probability.
- Lock the original prediction at kickoff.
- Retrieve the official final score/status from the configured provider.
- Settle each market as WON, LOST, VOID or PENDING using explicit market rules.
- Handle abandoned, postponed and cancelled matches as defined by settlement policy.
- Keep every historical selection, including losses and voids.
- Publish accuracy only from settled, eligible records and show sample size, date range, market, model version and calculation method.
- Report probability quality (Brier score/log loss) separately from simple win rate.
- Remove unsupported seeded claims such as unverified accuracy and VIP win percentages from public-facing metrics until the ledger supports them.

## 8. Authentication, authorisation and security

- Use Argon2id (or another maintained password hashing implementation) for passwords.
- Use short-lived access tokens and rotating, revocable refresh sessions; store refresh token hashes, not raw tokens.
- Enforce role and entitlement checks on the server for every protected endpoint.
- Add email/phone verification and secure password reset before public launch.
- Validate request bodies, query parameters, file inputs and payment callback payloads.
- Apply rate limits to authentication, public endpoints and payment callbacks.
- Configure CORS to the real frontend origins, secure headers, CSP and HTTPS.
- Use parameterised ORM queries; escape untrusted content and avoid unsafe `innerHTML` rendering in the frontend.
- Keep secrets out of Git, logs, client bundles and error responses.
- Add audit logging for login/security events, admin changes, VIP access changes and payment state transitions.
- Define backups, restore tests, retention and incident response before production launch.
- Never let service-worker caching expose account-specific or paid content to another user.

## 9. VIP subscriptions and payments

### VIP product

Support configurable plans (for example monthly, quarterly and annual), plan descriptions, trial/discount rules if desired, renewal dates, expiry, cancellation, grace period and entitlement history. VIP content must be protected by backend entitlements, not hidden only in the browser.

VIP features may include banker selections, daily shortlist, premium analysis and historical VIP performance. A banker is the strongest eligible risk-assessed selection under documented criteria—not a guaranteed result. Show risk and evidence, and keep performance reporting transparent.

### Payment architecture

Use a provider adapter so payment processing is replaceable. For a Kenya-first launch, evaluate M-Pesa Daraja as the initial gateway; confirm the exact payment channels, business account, callback URLs, credentials and settlement requirements before implementation. Do not assume payment success from a browser redirect.

Payment flow must include:

1. Server creates a pending transaction and unique idempotency reference.
2. Gateway initiates the payment.
3. Signed/authenticated provider callback is verified server-side.
4. Callback event is stored and processed idempotently.
5. Subscription/entitlement activates only after verified success.
6. Reconciliation job checks unresolved transactions.
7. Refunds, reversals, failed payments, expiry and cancellation update entitlement safely.

Never store card details. Payment provider credentials belong in deployment secrets. Live payment testing requires sandbox credentials first and explicit approval before production activation.

## 10. API surface (initial proposal)

All endpoints are versioned under `/api/v1`.

- `GET /health`, `GET /ready`
- `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`
- `GET /users/me`, `PATCH /users/me`
- `GET /countries`, `GET /competitions`, `GET /competitions/{id}/seasons`
- `GET /matches`, `GET /matches/{id}`, `GET /matches/{id}/statistics`
- `GET /predictions`, `GET /predictions/{id}`, `GET /predictions/performance`
- `GET /vip/plans`, `GET /vip/me`, `POST /vip/subscribe`, `POST /vip/cancel`
- `POST /payments/webhooks/{provider}`
- Admin-only sync, prediction publishing, settlement review, user/subscription management and audit endpoints.

Public read endpoints should be cacheable only when their data is genuinely public and freshness metadata is preserved.

## 11. Incremental delivery phases and exit criteria

### Phase 0 — Baseline and safety

- Preserve current UI, branding, PWA installability and working navigation.
- Record a baseline of current pages, assets, API behaviour and deployed frontend.
- Remove or clearly disable fabricated/random stats and unsupported accuracy claims.
- Add a documented data-source and freshness policy.

**Exit:** baseline captured; no misleading metrics or fake live data presented as verified.

### Phase 1 — Backend foundation

- Add FastAPI project, settings, health endpoints, PostgreSQL connection and Alembic.
- Add structured logging, error handling, CORS allowlist and environment template.
- Add CI with linting and unit tests.
- Add a development setup guide and safe `.env.example`.

**Exit:** backend boots locally; health/readiness and database tests pass; no secrets committed.

### Phase 2 — Football-data integration

- Add provider client, response schemas, competition discovery and fixture sync.
- Persist countries, competitions, seasons, teams and matches.
- Add rate-limit handling, freshness metadata and sync admin visibility.
- Connect existing frontend fixture and score views to backend read endpoints.

**Exit:** contract tests pass against mocked provider responses; live sandbox/manual smoke test confirms configured competitions; no direct browser API token.

### Phase 3 — Accounts and security

- Add registration/login, verification, password reset, refresh rotation and logout.
- Add user roles, protected routes, rate limits, audit logs and security tests.
- Review XSS and service-worker caching behaviour.

**Exit:** unauthorised access is rejected server-side; auth and security regression tests pass.

### Phase 4 — Prediction engine

- Implement baseline ratings and goal-probability model.
- Add feature validation, model versioning, historical backtesting and calibration reports.
- Publish predictions only when data-quality rules pass.

**Exit:** deterministic unit tests pass; no future-data leakage in backtests; probability outputs are valid and documented.

### Phase 5 — Results ledger and public performance

- Add immutable prediction records and settlement service.
- Sync official results and handle postponements/voids.
- Build transparent performance dashboard.

**Exit:** tests cover all settlement states; every metric is reproducible from persisted settled predictions.

### Phase 6 — VIP and payments

- Add VIP plans, subscription lifecycle, entitlements and protected VIP endpoints.
- Integrate chosen payment gateway in sandbox, verify callbacks, idempotency and reconciliation.
- Add admin tools for support and subscription audit.

**Exit:** payment sandbox tests pass; duplicate callbacks cannot double-charge or double-grant access; production activation waits for gateway credentials and owner approval.

### Phase 7 — Admin, operations and launch

- Add operational dashboard, sync health, moderation, user management and audit search.
- Configure production database, secrets, HTTPS, backups, monitoring and restore drills.
- Connect Vercel frontend to the deployed FastAPI API; configure allowed origins and deployment environments.
- Perform accessibility, mobile, load, security and end-to-end smoke tests.

**Exit:** documented deployment and rollback; monitored production services; backup restore verified; no critical/high security findings.

## 12. Test strategy

- **Unit:** provider mapping, calculations, probability normalisation, settlement rules, entitlements.
- **Contract:** football-data.org response fixtures and error/rate-limit scenarios.
- **Integration:** PostgreSQL migrations, auth/session lifecycle, sync idempotency, payment callback processing.
- **Security:** unauthorised access, privilege escalation, brute-force/rate-limit, injection/XSS, secret leakage, webhook forgery/replay.
- **End-to-end:** visitor views fixtures; registered user manages account; VIP user accesses paid content; expired/cancelled user loses access; admin reviews sync and settlement.
- **Regression:** existing navigation, PWA manifest, icons, responsive layouts and offline shell remain functional.

Tests must use deterministic fixtures and mocked external services by default. Live provider and payment smoke tests are separate, explicitly configured jobs.

## 13. Deployment and configuration

Expected backend configuration (names are illustrative and must never contain real values in Git):

- `APP_ENV`, `APP_SECRET_KEY`, `DATABASE_URL`
- `FOOTBALL_DATA_API_TOKEN`
- `FRONTEND_ORIGINS`
- `ACCESS_TOKEN_TTL_MINUTES`, `REFRESH_TOKEN_TTL_DAYS`
- `PAYMENT_PROVIDER` and provider-specific sandbox/production credentials
- `LOG_LEVEL`

Use separate development, test, staging and production settings. Vercel can continue serving the frontend; deploy FastAPI to a Python-capable host with persistent PostgreSQL and scheduled/background-job support. Configure the frontend API base URL per environment.

## 14. Risks and decisions to confirm before production

| Item | Current plan | Required before production |
|---|---|---|
| Competition coverage | football-data.org only | Verify desired competitions against subscribed plan |
| Global coverage | Do not promise unsupported leagues | Decide whether a second provider is needed after coverage review |
| VIP payment | Provider adapter; evaluate M-Pesa Daraja first | Confirm business account, channels, credentials and production approval |
| Subscription pricing | Configurable plans | Owner sets prices, durations, refunds and cancellation policy |
| Legal/compliance | No wagering or bet placement | Review local rules, consumer terms, privacy and payment obligations |
| Hosting | Vercel frontend + FastAPI service + PostgreSQL | Select backend host, database region, backups and budget |

## 15. First implementation increment

The first code increment should be **Phase 0 + Phase 1 only**:

1. Create the backend skeleton without changing the live frontend.
2. Add settings, health/readiness endpoints, PostgreSQL session setup and Alembic.
3. Add CI and initial tests.
4. Document local setup and environment variables.
5. Verify the current frontend/PWA still works unchanged.

Do not start prediction, VIP or payment code until this foundation is reviewed and green. Each phase should be delivered as a small branch/PR with tests and a short change log.
