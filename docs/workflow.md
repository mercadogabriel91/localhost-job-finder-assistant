# Daily workflow

Human-in-the-loop job search: Cursor finds and scores jobs; you swipe in the UI;
the backend starts one Cursor SDK agent per yes; you apply manually. **No auto-apply.**

Architecture overview: [`architecture.md`](architecture.md). Decisions: [`decisions.md`](decisions.md). Secrets: [`security.md`](security.md).

## One-time setup

1. **Env** — `cp .env.example .env` and fill local values.
   - Put your real **`CURSOR_API_KEY`** only in `.env` (gitignored). Create a user key at [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations).
   - Never put the key in `mcp.json`, docs, commits, or chat logs. Empty placeholder only in `.env.example`.
   - Usage bills the Cursor plan you already pay for (not a separate OpenAI/Anthropic key).
2. **Base CV** — copy the example and replace with your real content:
   ```bash
   cp data/cv/base.example.md data/cv/base.md
   # edit data/cv/base.md — never commit this file
   ```
3. **Dual MCP in Cursor** — copy [`cursor-mcp.example.json`](cursor-mcp.example.json) to a **local** `.cursor/mcp.json` (gitignored):
   ```bash
   cp docs/cursor-mcp.example.json .cursor/mcp.json
   # or: cp .cursor/mcp.json.example .cursor/mcp.json
   ```
   Restart Cursor (or reload MCP). You should see tools from both **`hiringcafe`** (search) and **`job-swipe`** (ingest / score / generate helpers).
4. **Stack** — from the repo root use the single entrypoint (Docker **db** + **web**, **host** FastAPI so Cursor SDK can spawn `mcp_server`):
   ```bash
   ./scripts/start.sh
   ```
   UI: `http://localhost:5173` · API: `http://localhost:8000/health`  
   Stop Docker services: `./scripts/start.sh down`  
   Do **not** use plain `docker compose up` for generation — the containerized API cannot find `mcp_server` (you will see `mcp_server not found at /app/mcp_server`).

## Daily loop

### 1. Start the stack

```bash
./scripts/start.sh
```

Leave that terminal open (uvicorn stays in the foreground). Search, swipe, and generate against it.

### 2. Search → ingest → score (Cursor chat)

In a Cursor chat with both MCPs enabled:

1. Use **HiringCafe** tools to search remote SWE roles. Respect rate limits — if you get **HTTP 429**, wait and retry; do not hammer the endpoint.
2. Call local MCP **`ingest_jobs`** with the results (source e.g. `hiringcafe`).
3. Call **`list_unscored_jobs`**, then **`update_job_score`** for each (and/or score during ingest). Prefer truthful overlap with `data/cv/base.md`; do not invent skills. Scores ≥ `MATCH_THRESHOLD` (default **0.8**) go to the swipe queue.

### 3. Swipe in the UI

Open the Swipe page. Yes / no (or ← / →). Optional cover-letter checkbox on yes.

- **No** → job rejected.
- **Yes** → UI returns immediately; status `pending_generation`. The **backend** starts a **new** Cursor SDK `Agent.prompt` for that application only (never resumed). The agent loads the JD and base CV through local MCP — **you do not paste either**.

### 4. Wait for documents → apply manually

Open **Applied**. Poll until status is `ready` (or `failed`).

- Download / open CV (and cover) from the row.
- Open the employer apply URL and submit yourself.
- Optionally mark the row applied in the UI.

### 5. Retry a failed generation (optional)

From the Applied UI **Retry**, or:

```http
POST /api/applications/{id}/generate
```

Fixes usually: set `CURSOR_API_KEY` in `.env` and restart the API, or place `data/cv/base.md`, then retry.

## Dual MCP roles

| Server | Config | Role |
|--------|--------|------|
| `hiringcafe` | `"url": "https://hiringcafe.com/api/mcp"` | Search only (rate-limited) |
| `job-swipe` | stdio → `uv run python -m mcp_server` | Ingest, score, generation context/save via FastAPI + `data/` |

`CURSOR_API_KEY` is **not** an MCP env var. The host-run FastAPI process reads it from `.env` when starting the SDK agent after a yes-swipe.

Copy-paste config: [`cursor-mcp.example.json`](cursor-mcp.example.json) · [`.cursor/mcp.json.example`](../.cursor/mcp.json.example).

## Troubleshooting

| Symptom | Likely cause | What to do |
|---------|--------------|------------|
| HiringCafe **429** / empty search | Rate limit | Back off; fewer broader searches; wait before retry |
| Empty swipe queue | Nothing scored ≥ threshold, or API down | Ingest + score in Cursor; check `MATCH_THRESHOLD`; `GET /api/jobs/queue` |
| Local MCP tools missing | Bad `cwd` / `uv` not on PATH | Fix `.cursor/mcp.json` paths; `cd mcp_server && uv sync`; call `ping` |
| Generation stuck `pending_generation` | SDK still running, or agent never saved | Wait; check API logs; Applied polls; if stuck, Retry |
| Status `failed`, **mcp_server not found at /app/...** | API running in Docker | Stop container API; use `./scripts/start.sh` (host uvicorn) |
| Status `failed`, notes mention **CURSOR_API_KEY** | Key missing/empty in process env | Put key in **`.env` only**; restart via `./scripts/start.sh`. Never hardcode the key |
| Status `failed`, notes mention **base.md** | No real CV on disk | Create `data/cv/base.md` (from `base.example.md`); retry |
| PDF / files 404 | Path or render issue | Confirm `DATA_DIR` and `data/applications/<id>/`; check API logs |
| Accidental key exposure | Key in git, chat, or mcp.json | Rotate at the Cursor dashboard; remove from git history if committed (ask before rewriting history) |

## Product rules (do not skip)

- **No auto-apply** — you submit on the employer site.
- CV variants **must not invent skills** — rephrase/reorder + JD keyword alignment only.
- Each yes-swipe = one new local SDK agent; usage bills the Cursor plan.
- See [`security.md`](security.md) before any commit.

## Specs

Implementation trail: [SPEC-10](../SPECS/10-mcp-server-skeleton.md) → [11](../SPECS/11-mcp-job-tools.md) → [13](../SPECS/13-mcp-generation-tools.md) → [14](../SPECS/14-cursor-wiring-and-workflow.md) (this doc).
