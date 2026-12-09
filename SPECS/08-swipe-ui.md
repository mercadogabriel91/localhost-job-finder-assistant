# SPEC-08 — Tinder-style swipe UI

## Goal

Implement the main swipe deck: show one queued job at a time, yes/no actions, load next.

## Dependencies

- SPEC-05 done
- SPEC-07 done

## In scope

- On load / after decision: `GET /api/jobs/queue?limit=1` (or prefetch a small stack)
- Card UI showing: title, company, location/remote, match score, truncated description, link to full apply URL (new tab)
- Expandable full description
- Actions: **No** / **Yes**
  - Yes may include checkbox “needs cover letter”
  - Calls `POST /api/swipe`
- Empty state when queue is empty (“No jobs to review — ask Cursor to ingest/score more”)
- Keyboard shortcuts: arrow left = no, arrow right = yes (optional but preferred)
- Loading and error states

## Out of scope

- Generating PDFs in the browser
- Applied gallery (SPEC-09)

## Requirements

1. Optimistic or disabled-button UX to prevent double submit.
2. After yes, user sees brief confirmation that application is `pending_generation`.
3. Mobile-usable layout (simple stacked buttons OK; drag gestures optional).

## Acceptance criteria

- [ ] With a queued job in DB, card renders real data.
- [ ] No removes it from future queue fetches.
- [ ] Yes creates application visible via API.
- [ ] Empty queue shows empty state.

## Files to create/touch

- `frontend/src/pages/SwipePage.tsx` (or equivalent)
- `frontend/src/components/JobCard.tsx`
- `frontend/src/api/jobs.ts`, `swipe.ts`

## Handoff

Mark SPEC-08 `done`. Next: SPEC-09.
