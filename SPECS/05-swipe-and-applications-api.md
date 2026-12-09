# SPEC-05 — Swipe yes/no + applications API

## Goal

Record swipe decisions and create application records for “yes” jobs awaiting document generation.

## Dependencies

- SPEC-04 done

## In scope

### `POST /api/swipe`
- Body: `{ "job_id": UUID, "decision": "yes" | "no", "needs_cover_letter"?: bool }`
- If job already has a swipe decision → 409
- `no` → insert `swipe_decisions`, set job `status=rejected`
- `yes` → insert `swipe_decisions`, set job `status=shortlisted`, create `applications` row with `status=pending_generation`

### `GET /api/applications`
- List applications with joined job summary (title, company, apply_url, match_score)
- Filter query: `status`

### `GET /api/applications/{id}`
- Full application + job detail + artifact paths

### `PATCH /api/applications/{id}`
- Update `status`, artifact path fields, `notes`, `needs_cover_letter` (used by MCP after generation)

## Out of scope

- Writing PDF files (SPEC-06/12)
- Frontend

## Requirements

1. Swipe is transactional (decision + job status + optional application in one DB transaction).
2. One application per job (DB unique + API error).
3. Queue endpoint from SPEC-04 must not return swiped jobs (join/exclude `swipe_decisions`).

## Acceptance criteria

- [ ] Yes swipe creates application `pending_generation`.
- [ ] No swipe does not create application.
- [ ] Double-swipe same job returns 409.
- [ ] Applications list returns joined job fields.

## Files to create/touch

- `backend/app/routers/swipe.py`
- `backend/app/routers/applications.py`
- `backend/app/services/swipe.py`

## Handoff

Mark SPEC-05 `done`. Next: SPEC-06.
