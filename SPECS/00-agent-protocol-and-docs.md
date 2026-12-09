# SPEC-00 — Agent protocol + architecture docs

## Status

Tracked in [`../PROGRESS.md`](../PROGRESS.md).

## Goal

Confirm the agent handoff system is complete and usable: protocol docs, architecture overview, and progress tracker are accurate and consistent. No application code.

## Dependencies

None.

## In scope

- Verify / finalize `AGENTS.md`, `PROGRESS.md`, `docs/architecture.md`, `SPECS/README.md`, and this specs tree.
- Add a short `docs/decisions.md` capturing locked product decisions from planning.

## Out of scope

- Docker, backend, frontend, MCP implementation.
- Adding the user's real CV.

## Requirements

1. `AGENTS.md` defines one-spec-per-session workflow and update rules for `PROGRESS.md`.
2. `PROGRESS.md` lists every spec 00–15 with status columns.
3. `docs/architecture.md` describes components and data lifecycle.
4. `docs/decisions.md` records: local MCP + Cursor (no LLM API keys), no auto-apply, Python/Postgres/React, Markdown CV source, HiringCafe for search.

## Acceptance criteria

- [ ] All files above exist and cross-link correctly.
- [ ] A new agent can determine the next `todo` spec from `PROGRESS.md` alone.
- [ ] No runtime services are required for this spec.

## Files to create/touch

- `AGENTS.md`
- `PROGRESS.md`
- `docs/architecture.md`
- `docs/decisions.md`
- `SPECS/**` (ensure index + specs present)

## Handoff

Mark SPEC-00 `done` in `PROGRESS.md`. Next: SPEC-01.

## Notes

Repo remote: `git@github.com:mercadogabriel91/localhost-job-finder-assistant.git`
