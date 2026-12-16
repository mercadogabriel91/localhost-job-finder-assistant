# job-swipe

Local personal toolkit to ingest remote software-engineering jobs, score them against a Markdown CV in Cursor, swipe yes/no in a Tinder-style UI, and generate ATS CV variants (via Cursor SDK + local MCP). **You apply manually — no auto-apply.**

Stack: Docker Compose → Postgres + FastAPI + React/Vite + local MCP. LLM work stays in Cursor (no OpenAI/Anthropic keys).

## Agents

Follow [`AGENTS.md`](AGENTS.md). Progress and next work live in [`PROGRESS.md`](PROGRESS.md) — pick the first `todo` whose dependencies are `done`. Specs: [`SPECS/`](SPECS/). Daily loop: [`docs/workflow.md`](docs/workflow.md). Architecture: [`docs/architecture.md`](docs/architecture.md). Secrets: [`docs/security.md`](docs/security.md).

## Quick start

1. Copy env: `cp .env.example .env` (put a real `CURSOR_API_KEY` in `.env` only when you want generation).
2. Copy the fictional CV: `cp data/cv/base.example.md data/cv/base.md` and edit with your real content (never commit `base.md`).
3. Optional dual MCP: `cp docs/cursor-mcp.example.json .cursor/mcp.json` then reload Cursor.
4. Start the app (Docker db + web, host API for CV generation):
   ```bash
   ./scripts/start.sh
   ```
5. Open UI `http://localhost:5173` · API health `http://localhost:8000/health`
6. Stop Docker pieces later: `./scripts/start.sh down`
7. Optional smoke (compose API only — not for generation): `./scripts/smoke.sh`
8. Re-seed demo jobs anytime (API must be up): `python3 scripts/seed_demo.py`

Daily loop details: [`docs/workflow.md`](docs/workflow.md).

## Demo seed

`scripts/seed_demo.py` upserts 4 remote SWE jobs scored ≥ 0.8 (swipe queue) plus 1 low-score job (stays out of queue). Source id `demo`.

## Git remote

```bash
git remote add origin git@github.com:mercadogabriel91/localhost-job-finder-assistant.git   # if missing
git push -u origin main
```

Do not force-push. Never commit `.env`, real CV, or `data/applications/**` — see [`docs/security.md`](docs/security.md).
