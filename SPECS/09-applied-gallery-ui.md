# SPEC-09 — Applied jobs gallery UI

## Goal

List applications and let the user open generated artifacts + employer apply URL.

## Dependencies

- SPEC-06 done
- SPEC-08 done

## In scope

- Page listing applications from `GET /api/applications`
- Show status badge (`pending_generation` | `ready` | `applied` | `failed`)
- For each row: job title, company, match score, dates
- Actions when files exist:
  - Open / download CV PDF
  - Open cover letter if present
  - Open `apply_url`
- Action: mark as `applied` via `PATCH` when user has submitted externally
- Filter tabs or select by status
- Clear empty/pending copy: if `pending_generation`, tell user to ask Cursor to process the generation queue

## Out of scope

- In-browser PDF editing
- Email sending

## Requirements

1. File links hit the SPEC-06 file endpoints.
2. UI does not crash when paths are null.
3. Status update to `applied` persists and refreshes list.

## Acceptance criteria

- [ ] Pending and ready applications both render correctly.
- [ ] Ready application with a dummy PDF downloads/opens.
- [ ] Mark applied works end-to-end.

## Files to create/touch

- `frontend/src/pages/AppliedPage.tsx`
- `frontend/src/api/applications.ts`
- related components

## Handoff

Mark SPEC-09 `done`. Next: SPEC-10 (if not done earlier).
