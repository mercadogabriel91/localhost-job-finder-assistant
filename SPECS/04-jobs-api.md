# SPEC-04 — Jobs ingest + swipe queue API

## Goal

HTTP API to upsert jobs and list the swipe queue (jobs waiting for a human decision).

## Dependencies

- SPEC-03 done

## In scope

### `POST /api/jobs/ingest`
- Body: one job or list of jobs with fields: `source`, `external_id`, `title`, `company`, `location`, `is_remote`, `apply_url`, `description_text`, optional `description_html`, `raw_json`, optional `match_score`, `match_rationale`
- Upsert on `(source, external_id)`
- New jobs default `status=ingested`; if `match_score` provided and ≥ `MATCH_THRESHOLD` (env, default `0.8`), set `status=queued`
- Return created/updated counts + ids

### `PATCH /api/jobs/{id}`
- Allow updating `match_score`, `match_rationale`, `status` (for MCP scoring path)

### `GET /api/jobs/queue`
- Returns jobs with `status=queued`, ordered by `match_score` desc nulls last, then `created_at`
- Query params: `limit` (default 20)

### `GET /api/jobs/{id}`
- Full job detail for the swipe card / MCP

## Out of scope

- Swipe yes/no (SPEC-05)
- HiringCafe network calls from the API (Cursor + HiringCafe MCP do search; API only stores)

## Requirements

1. Pydantic request/response models.
2. Idempotent ingest (second POST same external id updates, does not duplicate).
3. Never return jobs already in `swipe_decisions` from `/queue`.

## Acceptance criteria

- [ ] Ingest 2 jobs → appear in DB; re-ingest same external ids → still 2 rows.
- [ ] Job with score 0.9 becomes `queued` and appears in `/api/jobs/queue`.
- [ ] Job with score 0.5 stays `ingested` and is absent from queue.

## Files to create/touch

- `backend/app/routers/jobs.py`
- `backend/app/schemas/jobs.py`
- `backend/app/services/jobs.py`

## Handoff

Mark SPEC-04 `done`. Next: SPEC-05.
