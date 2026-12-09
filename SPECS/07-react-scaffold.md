# SPEC-07 — React/Vite scaffold + API client

## Goal

Create the frontend app shell in Docker, with routing placeholders and a typed API client pointing at FastAPI.

## Dependencies

- SPEC-03 done (API must exist for proxy/CORS; business pages come later)

## In scope

- Vite + React + TypeScript
- Basic layout: nav links for **Swipe** and **Applied**
- Placeholder pages for those routes
- `src/api/client.ts` wrapping `fetch` to `VITE_API_BASE_URL` (default `http://localhost:8000`)
- Dockerfile + `web` service in compose (dev server OK for v1)
- Simple, clean styling baseline (CSS modules or plain CSS) — no heavy UI kit required

## Out of scope

- Actual swipe gestures/cards (SPEC-08)
- Applied gallery details (SPEC-09)

## Requirements

1. `docker compose up --build web` serves the app.
2. Pages render without console errors.
3. API base URL configurable via env.

## Acceptance criteria

- [ ] Visiting the web URL shows shell with Swipe / Applied nav.
- [ ] Typecheck/build succeeds in container or documented local npm scripts.

## Files to create/touch

- `frontend/**`
- `frontend/Dockerfile`
- `docker-compose.yml` (`web` service)
- `.env.example` (`VITE_API_BASE_URL`, `WEB_PORT`)

## Handoff

Mark SPEC-07 `done`. Next: SPEC-08 (needs SPEC-05).
