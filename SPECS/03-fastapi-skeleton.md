# SPEC-03 — FastAPI skeleton + DB wiring

## Goal

Stand up a FastAPI app in Docker that connects to Postgres, exposes health, and shares settings/models with later API specs.

## Dependencies

- SPEC-02 done

## In scope

- `backend/app/` package: `main.py`, `config.py`, `db.py`, SQLAlchemy models mirroring SPEC-02
- Dockerfile for API; wire `api` service in `docker-compose.yml`
- Endpoints:
  - `GET /health` → `{ "status": "ok" }`
  - `GET /ready` → checks DB connectivity
- CORS enabled for local Vite origin
- `requirements.txt` or `pyproject.toml` with pinned-ish deps (fastapi, uvicorn, sqlalchemy, asyncpg or psycopg, alembic, pydantic-settings)

## Out of scope

- Jobs/swipe business routes (SPEC-04/05)
- MCP server

## Requirements

1. `docker compose up --build api db` serves API on configured port (default 8000).
2. `/health` and `/ready` work.
3. Models importable; migrations still work.

## Acceptance criteria

- [ ] Health endpoints return 200 when stack is up.
- [ ] `/ready` returns non-200 if DB is down.
- [ ] OpenAPI docs available at `/docs`.

## Files to create/touch

- `backend/app/**`
- `backend/Dockerfile`
- `backend/requirements.txt` or `pyproject.toml`
- `docker-compose.yml` (`api` service)

## Handoff

Mark SPEC-03 `done`. Next: SPEC-04 (API) — SPEC-07/10 can start after 03 in parallel tracks if needed, but default order is 04.
