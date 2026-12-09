# Decision log

| Decision | Choice | Why |
|----------|--------|-----|
| LLM access | Cursor subscription + **local MCP** | No vendor LLM API keys |
| Job search | HiringCafe remote MCP (`https://hiringcafe.com/api/mcp`) | Official, filtered, no public REST API |
| Auto-apply | **Not built** | Platforms disallow; human submits |
| Stack | Python FastAPI + Postgres + React/Vite | User preference; one Docker Compose |
| CV source | Markdown (`data/cv/base.md`) + optional screenshot reference | Editable variants; screenshot validates conversion |
| Matching threshold | Default **0.8** (`MATCH_THRESHOLD`) | User request for ≥80% overlap |
| Document generation | Cursor writes Markdown → local renderer makes PDF | Keeps LLM in Cursor; deterministic PDF |
| Apply artifacts | Stored under `data/applications/<id>/` with paths in DB | Local-only personal toolkit |

## Explicit non-goals (v1)

- LinkedIn/Indeed scraping
- Multi-user auth / cloud deploy
- Inventing skills on CV variants
