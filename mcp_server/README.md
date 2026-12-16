# Local MCP server (job-swipe)

Cursor-facing tools for this toolkit. The LLM lives in Cursor; this process only
exposes **tools** (and later resources) over the [Model Context Protocol](https://modelcontextprotocol.io/).

## Why MCP here?

| Piece | Role |
|-------|------|
| HiringCafe remote MCP | Search jobs (read-only) |
| **This local MCP** | Write/read our API + disk (ingest, score, generate) |
| FastAPI | Shared business logic; MCP prefers HTTP to the API over raw SQL |

Transport for Cursor: **stdio** (Cursor starts this as a subprocess; JSON-RPC on stdin/stdout). Do not put a Docker Compose service on the critical path for stdio — host-run is primary.

## Setup

```bash
# from repo root
cp -n .env.example .env   # if needed
cd mcp_server
uv sync
```

Optional env (also reads repo-root `.env`):

| Variable | Default | Meaning |
|----------|---------|---------|
| `API_BASE_URL` | `http://localhost:8000` | FastAPI base the tools will call |
| `DATA_DIR` | `../data` | Artifact root (reads `cv/base.md` for scoring) |
| `MATCH_THRESHOLD` | `0.8` | Score ≥ this → API queues the job |

## Run (host — primary)

```bash
# from mcp_server/
uv run python -m mcp_server
```

Or from repo root:

```bash
./scripts/run-mcp.sh
```

A healthy stdio server looks like it “hangs” with no prompt — it is waiting for
JSON-RPC on stdin. Stop with Ctrl+C. **Never** `print()` to stdout in tool code;
that breaks the protocol. Log to stderr if needed.

### MCP Inspector (manual acceptance)

With Node/`npx` available:

```bash
cd mcp_server
uv run mcp dev mcp_server/server.py
```

Or against the module entrypoint via the inspector’s command UI:

- Command: `uv`
- Args: `run` `python` `-m` `mcp_server`
- Cwd: `…/mcp_server`

You should see **`ping`**, job tools, and generation tools:
`ingest_jobs`, `update_job_score`, `list_unscored_jobs`, `get_job`,
`get_skill_profile`, `get_application_context`, `save_generated_documents`,
`list_pending_generations`. Calling `ping` returns roughly:

```json
{ "ok": true, "api_base": "http://localhost:8000" }
```

### Tiny stdio smoke (no Inspector UI)

```bash
cd mcp_server
uv run python ../scripts/mcp_ping_smoke.py
# With API up (docker compose): full ingest → score → queue check
uv run python ../scripts/mcp_job_tools_smoke.py
# Generation tools (yes-swipe + save PDF; no Cursor SDK key required)
uv run python ../scripts/mcp_generation_tools_smoke.py
```

## Cursor connector (dual MCP)

Daily loop + troubleshooting: [`docs/workflow.md`](../docs/workflow.md).

Copy the dual-MCP example into a **local** `.cursor/mcp.json` (gitignored):

```bash
cp docs/cursor-mcp.example.json .cursor/mcp.json
# or: cp .cursor/mcp.json.example .cursor/mcp.json
```

Committed examples ([`docs/cursor-mcp.example.json`](../docs/cursor-mcp.example.json), [`.cursor/mcp.json.example`](../.cursor/mcp.json.example)):

```json
{
  "mcpServers": {
    "job-swipe": {
      "command": "uv",
      "args": ["run", "python", "-m", "mcp_server"],
      "cwd": "${workspaceFolder}/mcp_server",
      "env": {
        "API_BASE_URL": "http://localhost:8000",
        "DATA_DIR": "${workspaceFolder}/data"
      }
    },
    "hiringcafe": {
      "url": "https://hiringcafe.com/api/mcp"
    }
  }
}
```

`${workspaceFolder}` is the repo root in Cursor. No secrets in these files — **`CURSOR_API_KEY` stays in `.env` only** (backend SDK), not in MCP `env`.

## Layout

```text
mcp_server/                 ← uv project
├── pyproject.toml
├── requirements.txt
├── README.md
└── mcp_server/             ← importable package (`python -m mcp_server`)
    ├── __main__.py
    ├── api_client.py       ← httpx → FastAPI
    ├── config.py           ← API_BASE_URL, DATA_DIR
    ├── server.py           ← MCPServer + ping
    └── tools/
        ├── jobs.py         ← ingest / score / list / get / skill_profile
        └── generation.py   ← application context + save documents
```

## Job tools (SPEC-11)

| Tool | Calls |
|------|--------|
| `ingest_jobs` | `POST /api/jobs/ingest` |
| `update_job_score` | `PATCH /api/jobs/{id}` (score ≥ 0.8 → queued) |
| `list_unscored_jobs` | `GET /api/jobs?unscored=true` |
| `get_job` | `GET /api/jobs/{id}` |
| `get_skill_profile` | `GET /api/skill-profile` + read `data/cv/base.md` |

Scoring notes (also in tool descriptions): do not invent skills; prefer remote SWE;
default queue threshold 0.8.

## Generation tools (SPEC-13)

| Tool | Calls |
|------|--------|
| `get_application_context` | `GET /api/applications/{id}` + read `data/cv/base.md` |
| `save_generated_documents` | `POST /api/applications/{id}/documents` (write MD, render PDF) |
| `list_pending_generations` | `GET /api/applications?status=pending_generation` (summaries only) |

Yes-swipe starts a Cursor SDK `Agent.prompt` in the **host-run** API. That agent
calls these tools once per application. Put `CURSOR_API_KEY` in `.env` (never commit it).

## Related docs

- Dual-MCP daily workflow → [`docs/workflow.md`](../docs/workflow.md)
- Secrets / what not to commit → [`docs/security.md`](../docs/security.md)
