# SPEC-14 — Cursor MCP wiring + daily workflow

## Goal

Document and add config snippets so a human + Cursor can run the daily loop without guessing.

## Dependencies

- SPEC-13 done

## In scope

- `docs/workflow.md` with the daily loop:
  1. `docker compose up`
  2. Cursor: HiringCafe search (remote MCP) → `ingest_jobs` → score → queue
  3. Human swipes in the UI. **Yes** returns immediately and the backend starts one Cursor SDK `Agent.prompt` for that application (local MCP loads the JD and base CV; no paste)
  4. Human opens the Applied gallery, waits until status is `ready`, and applies manually with the new files
  5. Optional: `POST /api/applications/{id}/generate` retries a `failed` row
- Example Cursor MCP config for:
  - Local job-swipe MCP (stdio command)
  - HiringCafe `https://hiringcafe.com/api/mcp`
- `docs/cursor-mcp.example.json` (or `.cursor/mcp.json.example`) — no secrets
- Short troubleshooting: 429 from HiringCafe, empty queue, generation stuck (`CURSOR_API_KEY`, missing `data/cv/base.md`)

## Out of scope

- Changing tool semantics
- User's real CV import (user will provide later; document where to put `data/cv/base.md`)

## Requirements

1. Copy-pasteable MCP config.
2. Workflow mentions rate limits and no auto-apply.
3. Links back to architecture + specs.

## Acceptance criteria

- [ ] A new agent/human can connect both MCPs from the docs alone.
- [ ] Workflow covers ingest → score → swipe → automatic Cursor SDK generation → manual apply.
- [ ] Workflow states that each yes-swipe starts a new local agent, the user does not paste the JD or CV, and usage bills the Cursor plan.

## Files to create/touch

- `docs/workflow.md`
- `docs/cursor-mcp.example.json`
- maybe `.cursor/mcp.json.example`

## Handoff

Mark SPEC-14 `done`. Next: SPEC-15.
