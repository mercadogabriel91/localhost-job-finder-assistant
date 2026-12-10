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

You should see tool **`ping`**. Calling it returns roughly:

```json
{ "ok": true, "api_base": "http://localhost:8000" }
```

### Tiny stdio smoke (no Inspector UI)

```bash
cd mcp_server
uv run python ../scripts/mcp_ping_smoke.py
```

## Cursor connector draft

Copy into a **local** `.cursor/mcp.json` (gitignored) or merge with HiringCafe later (SPEC-14). Example also at [`docs/cursor-mcp.example.json`](../docs/cursor-mcp.example.json):

```json
{
  "mcpServers": {
    "job-swipe": {
      "command": "uv",
      "args": ["run", "python", "-m", "mcp_server"],
      "cwd": "/ABS/PATH/TO/localhost-job-finder-assistant/mcp_server",
      "env": {
        "API_BASE_URL": "http://localhost:8000"
      }
    }
  }
}
```

Replace `/ABS/PATH/TO/...` with your machine path. No secrets belong in the committed example.

## Layout

```text
mcp_server/                 ← uv project
├── pyproject.toml
├── requirements.txt
├── README.md
└── mcp_server/             ← importable package (`python -m mcp_server`)
    ├── __main__.py
    ├── config.py           ← API_BASE_URL
    └── server.py           ← MCPServer + tools
```

## Out of scope (later specs)

- Job ingest / scoring tools → SPEC-11
- CV / cover generation tools → SPEC-13
- Final dual-MCP workflow docs → SPEC-14
