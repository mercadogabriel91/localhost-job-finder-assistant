# Architecture

## High-level flow

```mermaid
flowchart LR
  HiringCafe[HiringCafe_MCP]
  CursorChat[Cursor_chat]
  API[FastAPI]
  SDK[Cursor_SDK_agent]
  LocalMCP[Local_MCP]
  DB[(Postgres)]
  UI[React_Swipe_UI]
  Disk[data_PDFs]

  HiringCafe -->|search_jobs| CursorChat
  CursorChat -->|ingest_and_score| LocalMCP
  UI -->|swipe_yes| API
  API -->|Agent.prompt_one_job| SDK
  SDK --> LocalMCP
  LocalMCP --> API
  API --> DB
  API --> Disk
  UI --> API
```

## Responsibilities

| Component | Owns |
|-----------|------|
| HiringCafe remote MCP | Live job search (read-only, rate-limited) |
| Cursor chat | LLM scoring and ingest. You drive this while searching |
| Cursor SDK agent | CV/cover writing. The backend starts a **new** local agent per yes-swipe (`Agent.prompt`, never resumed) |
| Local MCP (`mcp_server/`) | Tools that agent calls: load one JD + base CV, save Markdown |
| FastAPI (`backend/`) | REST for the UI, and the trigger that starts the SDK agent |
| Postgres | Jobs, swipe decisions, applications, skill profile metadata |
| React (`frontend/`) | Swipe deck + applied gallery |
| `data/` | `cv/base.md`, generated `applications/<id>/cv.pdf`, `cover.md`/`cover.pdf` |

## Data lifecycle

1. **Ingest** — Cursor finds jobs (HiringCafe) → local MCP upserts into `jobs` with optional preliminary score.
2. **Queue** — UI shows jobs with status `queued` / score ≥ threshold (default 0.8 once scored).
3. **Swipe** — `no` → `rejected`; `yes` → create `applications` row with status `pending_generation` and return immediately.
4. **Generate** — The API starts one Cursor SDK `Agent.prompt` for that application id. The agent calls local MCP, which reads the job description and `data/cv/base.md` (nothing is pasted). It rewrites the CV (+ cover letter when the swipe asked for one), saves Markdown, and the PDF renderer runs. Status becomes `ready` or `failed`. The agent is disposed. The next yes-swipe starts a different agent with only that job.
5. **Apply** — UI shows apply URL + local files; user applies manually → optional status `applied`.

## Daily use

See [`workflow.md`](workflow.md) for dual-MCP setup (HiringCafe + local job-swipe), the ingest → score → swipe → SDK generate → manual apply loop, and troubleshooting (`CURSOR_API_KEY`, missing `data/cv/base.md`, HiringCafe 429).

## Non-goals (v1)

- Auto-submit applications
- LinkedIn / Indeed scraping
- Multi-user auth
- Cloud hosting
