# SPEC-01 — Repo skeleton + Docker Compose shell

## Goal

Create the monorepo directory layout and a `docker-compose.yml` that can start Postgres (and stub service definitions for api/web that will be filled in later specs).

## Dependencies

- SPEC-00 done

## In scope

- Directory layout: `backend/`, `frontend/`, `mcp_server/`, `data/`, `scripts/`
- Root `.gitignore` (Python/Node/`data` artifacts/`.env`)
- `docker-compose.yml` with:
  - `db` (Postgres 16, named volume, healthcheck)
  - placeholder `api` and `web` services (can be minimal stubs or commented until SPEC-03/07 — prefer real service shells that build once those dirs have Dockerfiles)
- `.env.example` with `POSTGRES_*`, `DATABASE_URL`, `API_PORT`, `WEB_PORT`
- Empty `data/.gitkeep` and `data/cv/.gitkeep`, `data/applications/.gitkeep`
- Minimal placeholder `backend/Dockerfile` and `frontend/Dockerfile` only if needed for compose validity; otherwise document that SPEC-03/07 add them

## Out of scope

- Database schema/migrations
- FastAPI / React application code
- MCP server code

## Requirements

1. `docker compose config` validates.
2. `docker compose up -d db` starts Postgres; healthcheck passes.
3. Sensitive `.env` is gitignored; `.env.example` is committed.
4. `data/applications/` and generated PDFs are gitignored patterns.

## Acceptance criteria

- [ ] Compose brings up healthy Postgres.
- [ ] Repo layout matches `AGENTS.md`.
- [ ] Fresh clone + copy `.env.example` → `.env` is enough to start `db`.

## Files to create/touch

- `docker-compose.yml`
- `.gitignore`
- `.env.example`
- `backend/`, `frontend/`, `mcp_server/`, `data/`, `scripts/` placeholders
- Optional stub Dockerfiles / README stubs

## Handoff

Mark SPEC-01 `done`. Next: SPEC-02.
