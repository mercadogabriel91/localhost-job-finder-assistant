# SPEC-11 — MCP tools: ingest + score jobs

## Goal

Expose MCP tools so Cursor can store HiringCafe (or other) results and write match scores into the DB via the API.

## Dependencies

- SPEC-04 done
- SPEC-10 done

## In scope

### Tools

1. **`ingest_jobs`**
   - Args: array of job objects (same shape as API ingest)
   - Calls `POST /api/jobs/ingest`
   - Returns upsert summary

2. **`update_job_score`**
   - Args: `job_id`, `match_score` (0–1), `match_rationale`, optional force `status`
   - Calls `PATCH /api/jobs/{id}`
   - If score ≥ threshold, ensure status becomes `queued` (API should already do this; tool documents it)

3. **`list_unscored_jobs`**
   - Args: `limit`
   - Returns jobs with `match_score` IS NULL and not yet swiped (via API — add thin endpoint if needed, e.g. `GET /api/jobs?unscored=true`)

4. **`get_job`**
   - Args: `job_id`
   - Full description for scoring context

5. **`get_skill_profile`**
   - Returns latest `skill_profile` + path to `data/cv/base.md` contents (read file) so Cursor can score

### Notes for Cursor (tool descriptions must say)

- Do not invent skills when scoring.
- Prefer remote SWE roles.
- Default queue threshold 0.8.

## Out of scope

- Calling HiringCafe from this server (Cursor uses HiringCafe MCP separately)
- CV PDF generation

## Requirements

1. Tools are idempotent where applicable.
2. Errors from API surfaced as tool errors with useful messages.
3. If `list_unscored_jobs` needs a new API query, add it under this spec (small, allowed).

## Acceptance criteria

- [ ] Ingest via MCP → rows in DB.
- [ ] Score via MCP → job appears in swipe queue when ≥ 0.8.
- [ ] Unscored listing works for a fresh ingest without scores.

## Files to create/touch

- `mcp_server/tools/jobs.py`
- possibly `backend/app/routers/jobs.py` query extras

## Handoff

Mark SPEC-11 `done`. Next: SPEC-12.
