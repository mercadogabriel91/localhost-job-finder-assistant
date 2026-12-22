# Progress tracker

**Agents: update this file when you start and finish a spec.**  
Statuses: `todo` | `in_progress` | `done` | `blocked`

| Spec | Title | Status | Started | Completed | Notes |
|------|-------|--------|---------|-----------|-------|
| [00](SPECS/00-agent-protocol-and-docs.md) | Agent protocol + architecture docs | `done` | 2026-12-09 | 2026-12-09 | Specs tree, AGENTS.md, architecture, decisions authored |
| [01](SPECS/01-repo-skeleton-and-compose.md) | Repo skeleton + Docker Compose shell | `done` | 2026-12-09 | 2026-12-09 | Compose + dirs + .env.example; `db` healthy (api filled in SPEC-03; web still stub under profile `app`) |
| [02](SPECS/02-postgres-schema.md) | Postgres schema + migrations | `done` | 2026-12-09 | 2026-12-09 | Alembic + SQLAlchemy models (`jobs`, `swipe_decisions`, `applications`, `skill_profile`); host DB port default 5433 |
| [03](SPECS/03-fastapi-skeleton.md) | FastAPI skeleton + DB wiring | `done` | 2026-12-09 | 2026-12-09 | FastAPI app (`main`/`config`/`db`), CORS, `/health`+`/ready`, real Dockerfile; `api` no longer under compose profile |
| [04](SPECS/04-jobs-api.md) | Jobs ingest + swipe queue API | `done` | 2026-12-09 | 2026-12-09 | `POST /api/jobs/ingest` upsert, `PATCH/GET /api/jobs/{id}`, `GET /api/jobs/queue` (excludes swiped); schemas/services/routers under `backend/app/` |
| [05](SPECS/05-swipe-and-applications-api.md) | Swipe yes/no + applications API | `done` | 2026-12-10 | 2026-12-10 | `POST /api/swipe` (yes→app pending_generation, no→rejected, 409 on double); `GET/PATCH /api/applications` with joined job fields; routers/services/schemas under `backend/app/` |
| [06](SPECS/06-artifact-storage.md) | Local artifact storage + file serving | `done` | 2026-12-10 | 2026-12-10 | `DATA_DIR` + `artifacts.py` safe-join; `GET /api/applications/{id}/files/{kind}`; compose `./data:/data`; relative DB paths |
| [07](SPECS/07-react-scaffold.md) | React/Vite scaffold + API client | `done` | 2026-12-10 | 2026-12-10 | Vite+React+TS shell; Swipe/Applied placeholders; `src/api/client.ts`; `web` service (no profile); `VITE_API_BASE_URL` in `.env.example` |
| [08](SPECS/08-swipe-ui.md) | Tinder-style swipe UI | `done` | 2026-12-10 | 2026-12-10 | `JobCard` + `SwipePage` deck; `api/jobs.ts`+`swipe.ts`; yes/no + cover checkbox, ←/→ keys, empty/loading/error, pending_generation toast |
| [09](SPECS/09-applied-gallery-ui.md) | Applied jobs gallery UI | `done` | 2026-12-10 | 2026-12-10 | `AppliedPage` + `ApplicationRow`; `api/applications.ts`; status filter tabs; file links via `applicationFileUrl`; mark applied PATCH |
| [10](SPECS/10-mcp-server-skeleton.md) | Local MCP server skeleton | `done` | 2026-12-10 | 2026-12-10 | `mcp_server/` MCPServer (mcp 2.x) stdio + `ping`; `API_BASE_URL`; README + `scripts/run-mcp.sh` + `scripts/mcp_ping_smoke.py`; draft `docs/cursor-mcp.example.json` |
| [11](SPECS/11-mcp-job-tools.md) | MCP tools: ingest + score jobs | `done` | 2026-12-14 | 2026-12-14 | MCP tools in `mcp_server/tools/jobs.py`; `GET /api/jobs?unscored=true`; `GET /api/skill-profile`; PATCH auto-queues ≥ threshold; smoke: `scripts/mcp_job_tools_smoke.py` |
| [12](SPECS/12-cv-pdf-pipeline.md) | Markdown CV → ATS PDF pipeline | `done` | 2026-12-14 | 2026-12-14 | WeasyPrint `pdf_render.render_cv_pdf`; `pdf_assets/ats.css`; example `data/cv/base.example.md`; Dockerfile pango/cairo/fonts; smoke `./scripts/render-example-cv.sh`. 2026-12-16: header contact renders as a vertical labeled stack; tighter Letter layout so a base-length CV stays one page. 2026-12-22: rebuilt stale `api` image; Compose mounts `./backend/app` so Docker PDF renders use the current template |
| [13](SPECS/13-mcp-generation-tools.md) | MCP tools: CV/cover generation | `done` | 2026-12-15 | 2026-12-15 | MCP `get_application_context` / `save_generated_documents`; backend `generation.py` + `documents` + retry; Applied polls pending; smoke `scripts/mcp_generation_tools_smoke.py`; host-run API for SDK |
| [14](SPECS/14-cursor-wiring-and-workflow.md) | Cursor MCP wiring + daily workflow | `done` | 2026-12-16 | 2026-12-16 | `docs/workflow.md` daily loop + troubleshooting; dual-MCP examples (`docs/cursor-mcp.example.json`, `.cursor/mcp.json.example`); security notes keep `CURSOR_API_KEY` in `.env` only |
| [15](SPECS/15-smoke-seed-and-readme.md) | Seed data, smoke test, root README | `done` | 2026-12-16 | 2026-12-16 | Root `README.md`; `scripts/seed_demo.py` (4 high + 1 low); `scripts/smoke.sh` passes; post-hoc `scripts/start.sh` (host API + compose db/web) + workflow/README entrypoint |
| [16](SPECS/16-local-openats-cv-audit.md) | Local OpenATS CV audit | `done` | 2026-12-15 | 2026-12-15 | [Offline workflow](docs/local-cv-audit.md); pinned OpenATS, compared a master candidate and two role variants against fixed job snapshots, verified PDF parsing; private artifacts under `data/tmp/cv-review/` |

## Blockers / decisions log

| Date | Item | Resolution |
|------|------|------------|
| 2026-12-09 | No external LLM API keys | Cursor subscription + local MCP only. Reaffirmed 2026-12-10: no paid generation API |
| 2026-12-10 | Fresh context per CV | Backend starts one Cursor SDK `Agent.prompt` per yes-swipe (local, not resumed). MCP loads that JD + base CV. Key bills the Cursor plan. See SPEC-13 |
| 2026-12-09 | Auto-apply | Out of scope; human submits applications |
| 2026-12-09 | CV input | Local only: `data/cv/base.md` + `data/cv/base.screenshot.png` (gitignored; never commit) |
| 2026-12-09 | Git remote | `origin` = `git@github.com:mercadogabriel91/localhost-job-finder-assistant.git` (cloned; initial push pending first commit) |
| 2026-12-09 | Secrets policy | Never commit `.env`, real CV, application PDFs/MD, keys; see `docs/security.md` + hardened `.gitignore` |
| 2026-12-09 | Postgres host port | Default `POSTGRES_PORT=5433` (compose → container 5432) to avoid macOS Homebrew Postgres on 5432 |
| 2026-12-22 | Docker PDF template drift | `api` image is rebuilt after renderer/CSS changes; Compose mounts `./backend/app` so container renders cannot keep an old CV layout |

## How to pick work

1. First row with Status `todo` whose dependency specs are all `done`.
2. If something is `blocked`, do not skip ahead past it unless the blocker is unrelated to later specs (prefer fixing the blocker).
