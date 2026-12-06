# Phase 0 baseline audit

**Repository:** johnloreng/sirleegameprediction  
**Baseline branch:** main  
**Implementation branch:** implementation/phase-0-1  
**Audit date:** 2026-12-06

## Existing product baseline
- Static HTML, CSS and JavaScript Progressive Web App.
- Existing design: obsidian background (#07090E), neon emerald (#00FF87), gold (#F59E0B).
- Existing mobile-first navigation, match cards, archive, standings, VIP section, manifest and service worker are retained.
- Frontend assets remain in root index.html, css/, js/, icons/, manifest.json and sw.js.
- No backend service, durable central database, server-side authentication or payment entitlement service existed at audit time.

## Confirmed risks
1. js/api.js calls ESPN endpoints directly from the browser; football-data.org integration is not yet present.
2. Optional provider settings are read from browser localStorage. The legacy browser-stored API key has been removed and any existing sirlee_api_key value is cleared; provider credentials must be server-side secrets.
3. Missing team ranks and xG values were filled using Math.random(); these are not provider statistics.
4. The archive was seeded with hard-coded historical matches and described as verified, despite being browser-local and lacking a central audit trail.
5. UI and referral copy contained unsupported win-rate/VIP accuracy claims (88.9%, 88.4%, 94.2%, 91.0%, 100%).
6. Dynamic innerHTML rendering needs safe handling before untrusted provider values are introduced.
7. Service-worker caching lacked an explicit public/private API boundary.
8. Some legacy match/statistics data is static or locally seeded and must be treated as sample content until sourced and reconciled.

## Phase 0 changes
- Remove fabricated random ranks, xG and placeholder team statistics from the ESPN parsing path.
- Disable seeded historical "verified" archive records.
- Replace unsupported accuracy claims and proof messaging with "not measured / sample data" wording.
- Update README to accurately describe the frontend and backend.
- Restrict service-worker caching to static assets and bypass API/private requests.

## Phase 1 target
Introduce FastAPI under backend/, environment-based configuration, PostgreSQL connectivity, health/readiness endpoints, CORS allowlisting, dependency management, linting and automated tests. Do not replace or redesign the existing frontend.

## Remaining limitations
- Legacy ESPN integration remains temporarily until football-data.org backend integration.
- Legacy localStorage and dynamic HTML rendering need further hardening before accounts or VIP content.
- /ready reports not-ready until PostgreSQL is configured and reachable.
- This increment does not configure production hosting, API keys, payment gateway or live data.
