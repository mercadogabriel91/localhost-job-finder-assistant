# Architecture

## High-level flow

```mermaid
flowchart LR
  HiringCafe[HiringCafe_MCP]
  Cursor[Cursor_Agent]
  LocalMCP[Local_MCP]
  API[FastAPI]
  DB[(Postgres)]
  UI[React_Swipe_UI]
  Disk[data_PDFs]

  HiringCafe -->|search_jobs| Cursor
  Cursor -->|ingest_score_generate| LocalMCP
  LocalMCP --> API
  API --> DB
  UI --> API
  LocalMCP --> Disk
  API --> Disk
```

## Responsibilities

| Component | Owns |
|-----------|------|
| HiringCafe remote MCP | Live job search (read-only, rate-limited) |
| Cursor agent | LLM scoring, CV/cover writing, orchestration prompts |
| Local MCP (`mcp_server/`) | Tools that write/read DB + files for Cursor |
| FastAPI (`backend/`) | REST for UI + shared business logic used by MCP |
| Postgres | Jobs, swipe decisions, applications, skill profile metadata |
| React (`frontend/`) | Swipe deck + applied gallery |
| `data/` | `cv/base.md`, generated `applications/<id>/cv.pdf`, `cover.md`/`cover.pdf` |

## Data lifecycle

1. **Ingest** — Cursor finds jobs (HiringCafe) → local MCP upserts into `jobs` with optional preliminary score.
2. **Queue** — UI shows jobs with status `queued` / score ≥ threshold (default 0.8 once scored).
3. **Swipe** — `no` → `rejected`; `yes` → create `applications` row with status `pending_generation`.
4. **Generate** — Cursor calls local MCP → writes Markdown variant + PDFs → status `ready`.
5. **Apply** — UI shows apply URL + local PDF paths; user applies manually → optional status `applied`.

## Non-goals (v1)

- Auto-submit applications
- LinkedIn / Indeed scraping
- Multi-user auth
- Cloud hosting
