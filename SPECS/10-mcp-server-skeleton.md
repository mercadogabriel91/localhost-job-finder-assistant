# SPEC-10 — Local MCP server skeleton

## Goal

Add a local MCP server process Cursor can attach to, with a ping/health tool and shared config to reach the API or DB.

## Dependencies

- SPEC-03 done

## In scope

- Python MCP server under `mcp_server/` using the official MCP Python SDK (or `mcp` package)
- Transport: **stdio** (simplest for Cursor) documented clearly; optional SSE later
- Tool: `ping` → `{ "ok": true, "api_base": ... }`
- Shared settings: `API_BASE_URL` (prefer calling FastAPI rather than duplicating DB access when possible)
- `mcp_server/README.md` with how to run locally
- Compose service optional for stdio (stdio is usually host-run by Cursor); document host run as primary

## Out of scope

- Job/CV tools (SPEC-11/13)
- Cursor `mcp.json` final wiring (SPEC-14) — may add a draft snippet

## Requirements

1. `tools/list` shows `ping`.
2. Server starts with `python -m mcp_server` (or documented entrypoint).
3. Dependencies listed in `mcp_server/requirements.txt` or workspace pyproject.

## Acceptance criteria

- [ ] Manual run + MCP inspector or simple client can call `ping`.
- [ ] README includes Cursor connector URL/command draft.

## Files to create/touch

- `mcp_server/**`
- optional root script `scripts/run-mcp.sh`

## Handoff

Mark SPEC-10 `done`. Next: SPEC-11.
