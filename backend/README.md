# Backend

FastAPI API + shared SQLAlchemy models / Alembic migrations.

## Setup

```bash
# from repo root
cp -n .env.example .env   # if needed
cd backend
uv sync
```

`DATABASE_URL` comes from the repo-root `.env` (default host port **5433** so it does not clash with a local Postgres on 5432).

## Run API (Docker)

```bash
# from repo root
docker compose up --build api db
```

- Health: `GET http://localhost:8000/health`
- Ready (DB check): `GET http://localhost:8000/ready`
- OpenAPI: `http://localhost:8000/docs`
- Artifacts: `GET /api/applications/{id}/files/{cv_pdf|cv_md|cover_pdf|cover_md}`
- Unscored jobs (MCP): `GET /api/jobs?unscored=true`
- Skill profile (MCP): `GET /api/skill-profile` (latest row or null)

### Local CV + generated files

Place your real CV at **`data/cv/base.md`** (repo root; gitignored). Optional reference screenshot: `data/cv/base.screenshot.png`.

Generated packets land under `data/applications/<application_id>/` (`cv.md` / `cv.pdf`, optional `cover.md` / `cover.pdf`). Paths stored in Postgres are **relative to `DATA_DIR`** (e.g. `applications/<id>/cv.pdf`). Compose mounts `./data` → `/data` and sets `DATA_DIR=/data`.

### Markdown → ATS PDF (SPEC-12)

Shared renderer: `app.services.pdf_render.render_cv_pdf(md_path, pdf_path)` (WeasyPrint + `pdf_assets/ats.css`). Same function for CVs and cover letters.

Smoke (example fictional CV → temp PDF + text extract check):

```bash
# from repo root
./scripts/render-example-cv.sh
```

Render any Markdown locally (API image has WeasyPrint system libs; host needs Pango/Cairo fonts):

```bash
# via Docker (recommended). Rebuild so the image has current WeasyPrint deps;
# Compose also mounts ./backend/app so the renderer/CSS match the repo.
docker compose build api
docker compose run --rm --no-deps \
  -v "$(pwd)/data:/data:ro" -v /tmp:/out \
  api uv run python -m app.services.pdf_render \
  /data/cv/base.example.md /out/base.example.pdf

# or on the host (from backend/, after `uv sync`)
uv run python -m app.services.pdf_render ../data/cv/base.example.md /tmp/base.example.pdf
```


Local (without Docker for the API):

```bash
# from backend/, with db already up
set -a && source ../.env && set +a
uv run uvicorn app.main:app --reload --port 8000
```

### CV / cover generation (SPEC-13)

Yes-swipe returns immediately, then a background worker starts one Cursor SDK
`Agent.prompt` per application (local MCP loads the JD + `data/cv/base.md`).

**Host-run API is required for generation** (Docker `api` cannot spawn the local
Cursor agent + `mcp_server` against the repo). Prefer the repo entrypoint
`./scripts/start.sh` (Compose `db`+`web`, host uvicorn). Or keep `db` in Compose
and run uvicorn on the host as above.

| Env | Purpose |
|-----|---------|
| `CURSOR_API_KEY` | Cursor dashboard user key (`.env` only; empty in `.env.example`) |
| `CURSOR_MODEL` | Default `composer-2.5` with SDK `fast=false` |
| `API_BASE_URL` | Callback URL for the spawned MCP (`http://localhost:8000`) |
| `REPO_ROOT` | Optional; auto-discovered via `AGENTS.md` when empty |

Retry: `POST /api/applications/{id}/generate` (pending or failed).
MCP save path: `POST /api/applications/{id}/documents`.

Smoke (MCP tools only — no SDK key needed):

```bash
cd mcp_server && uv run python ../scripts/mcp_generation_tools_smoke.py
```

## Migrations

Start Postgres, then apply:

```bash
# from repo root
docker compose up -d db

# from backend/
set -a && source ../.env && set +a
uv run alembic upgrade head
```

Re-running `alembic upgrade head` is a no-op once current.

Useful commands:

| Command | Purpose |
|---------|---------|
| `uv run alembic current` | Show applied revision |
| `uv run alembic history` | List revisions |
| `uv run alembic upgrade head` | Apply pending migrations |
| `uv run alembic downgrade -1` | Roll back one revision |

New revisions (after model changes):

```bash
uv run alembic revision --autogenerate -m "describe_change"
uv run alembic upgrade head
```

## Schema (v1)

Tables: `jobs`, `swipe_decisions`, `applications`, `skill_profile` — see `app/models.py`.
