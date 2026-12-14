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

Local (without Docker for the API):

```bash
# from backend/, with db already up
set -a && source ../.env && set +a
uv run uvicorn app.main:app --reload --port 8000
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
