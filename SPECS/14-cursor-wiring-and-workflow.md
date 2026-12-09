# SPEC-14 — Cursor MCP wiring + daily workflow

## Goal

Document and add config snippets so a human + Cursor can run the daily loop without guessing.

## Dependencies

- SPEC-13 done

## In scope

- `docs/workflow.md` with the daily loop:
  1. `docker compose up`
  2. Cursor: HiringCafe search (remote MCP) → `ingest_jobs` → score → queue
  3. Human swipes in UI
  4. Cursor: `list_pending_generations` → write variants → `save_generated_documents`
  5. Human opens Applied gallery and applies manually
- Example Cursor MCP config for:
  - Local job-swipe MCP (stdio command)
  - HiringCafe `https://hiringcafe.com/api/mcp`
- `docs/cursor-mcp.example.json` (or `.cursor/mcp.json.example`) — no secrets
- Short troubleshooting: 429 from HiringCafe, empty queue, pending_generation stuck

## Out of scope

- Changing tool semantics
- User's real CV import (user will provide later; document where to put `data/cv/base.md`)

## Requirements

1. Copy-pasteable MCP config.
2. Workflow mentions rate limits and no auto-apply.
3. Links back to architecture + specs.

## Acceptance criteria

- [ ] A new agent/human can connect both MCPs from the docs alone.
- [ ] Workflow covers ingest → swipe → generate → apply.

## Files to create/touch

- `docs/workflow.md`
- `docs/cursor-mcp.example.json`
- maybe `.cursor/mcp.json.example`

## Handoff

Mark SPEC-14 `done`. Next: SPEC-15.
