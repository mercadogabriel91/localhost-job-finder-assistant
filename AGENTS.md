# Agent instructions — job-swipe

Read this file **and** [`PROGRESS.md`](PROGRESS.md) before doing any work.

## What this project is

Local personal toolkit to:

1. Ingest remote software-engineering jobs (via HiringCafe MCP + optional REST feeds)
2. Score them against a Markdown CV (Cursor does LLM work — no external LLM API keys)
3. Swipe yes/no in a Tinder-style React UI
4. On yes: the backend starts a **new Cursor SDK agent** for that job only. The agent uses local MCP to read the JD + base CV and write an ATS CV variant (+ cover letter when needed). PDFs land on disk; paths go in Postgres
5. You apply manually — **no auto-apply**

Stack: **Docker Compose** → Postgres + FastAPI (Python) + React/Vite + local MCP server for Cursor.

## Mandatory workflow for every agent

1. Open [`PROGRESS.md`](PROGRESS.md). Find the first spec with status `todo`.
2. Open that spec under [`SPECS/`](SPECS/). Confirm its dependencies are `done`.
3. Set that spec to `in_progress` in `PROGRESS.md` (and set `Started` date).
4. Implement **only** that spec. Do not start the next one in the same session unless the user explicitly asks.
5. Meet every acceptance criterion in the spec.
6. Update `PROGRESS.md`: status `done`, `Completed` date, short notes of what changed / where.
7. Stop. Leave a 3–6 line handoff summary for the next agent.

## Rules

- **One spec per agent session** (default). Clean context is the point.
- **Never rebuild** something marked `done` in `PROGRESS.md` unless the user asks to revise that spec.
- **Do not edit** [`SPECS/`](SPECS/) requirement text unless the user changes product intent — then update the spec *and* note it in `PROGRESS.md`.
- Prefer small, reviewable diffs. No drive-by refactors outside the active spec.
- **No sensitive data in git, ever.** Read [`docs/security.md`](docs/security.md) before committing.
- Never commit: `.env`, real CV (`data/cv/base.md`, screenshots), `data/applications/**`, keys, tokens, DB dumps.
- Only placeholders belong in git (`.env.example`, fictional `base.example.md`).
- No LLM vendor API keys are required for the core flow (Cursor + local MCP).
- Generated PDFs and CV source live under `data/` (gitignored except fixtures/examples).
- Before `git commit` / `git push`: review `git status` and `git diff --cached` against `docs/security.md`.

## Where things live

```text
job-swipe/
├── AGENTS.md              ← you are here
├── PROGRESS.md            ← source of truth for what's done
├── SPECS/                 ← numbered implementation specs
├── docs/                  ← architecture + daily workflow
├── docker-compose.yml
├── backend/               ← FastAPI + DB models/migrations
├── frontend/              ← React/Vite swipe UI
├── mcp_server/            ← local MCP for Cursor
├── data/                  ← CV source, generated PDFs (gitignored)
└── scripts/               ← smoke tests, helpers
```

## Product constraints (do not violate)

- Human-in-the-loop apply only (open employer URL; user submits).
- CV variants must **not invent skills** — only rephrase/reorder truthful content + JD keyword alignment.
- Scoring stays in a Cursor chat via local MCP. CV generation is a **Cursor SDK** `Agent.prompt` started by the backend, one new agent per application, never resumed. Do not add an OpenAI/Anthropic key.
- `CURSOR_API_KEY` is a Cursor dashboard key and bills the existing Cursor plan. It lives only in gitignored `.env`.
- The SDK agent must load the JD and base CV through MCP tools. The user does not paste them.
- HiringCafe remote MCP (`https://hiringcafe.com/api/mcp`) is for search only; respect rate limits.
