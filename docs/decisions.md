# Decision log

| Decision | Choice | Why |
|----------|--------|-----|
| LLM access | Cursor subscription only | No OpenAI/Anthropic keys. Generation uses the **Cursor SDK**, which bills the same plan as the IDE (2026-12-10) |
| Job search | HiringCafe remote MCP (`https://hiringcafe.com/api/mcp`) | Official, filtered, no public REST API |
| Auto-apply | **Not built** | Platforms disallow; human submits |
| Stack | Python FastAPI + Postgres + React/Vite | User preference; one Docker Compose |
| CV source | Markdown (`data/cv/base.md`) + optional screenshot reference | Editable variants; screenshot validates conversion |
| Matching threshold | Default **0.8** (`MATCH_THRESHOLD`) | User request for ≥80% overlap |
| Document generation | Yes-swipe → backend calls `Agent.prompt` (Cursor SDK, local) once per application. That agent uses local MCP to read the JD + base CV and save Markdown. Renderer makes the PDF | Automation without paste. Each `prompt` is a new agent, so context does not carry over |
| Generation model | `composer-2.5` with `fast=false` | Strong enough for a short truthful rewrite. Standard pricing ($0.50 / $2.50 per 1M tokens). Fast is the SDK default if `fast` is omitted and costs about 6× more. `auto` can switch models between jobs |
| Apply artifacts | Stored under `data/applications/<id>/` with paths in DB | Local-only personal toolkit |

## Explicit non-goals (v1)

- LinkedIn/Indeed scraping
- Multi-user auth / cloud deploy
- Inventing skills on CV variants
