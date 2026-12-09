# SPEC-15 — Seed data, smoke test, root README

## Goal

Make the project demoable end-to-end with fake data, and write the root README. Prepare for adding the user's GitHub remote (URL provided by user).

## Dependencies

- SPEC-14 done

## In scope

- `scripts/seed_demo.py` (or HTTP-based seed): 3–5 fake remote SWE jobs with scores ≥ 0.8, plus 1 low-score job
- `scripts/smoke.sh`: compose up, migrate, health check, ingest sample, queue non-empty
- Root `README.md`: what it is, quick start, link to `AGENTS.md` / `PROGRESS.md` / workflow
- Placeholder `data/cv/base.example.md` already from SPEC-12 — ensure README says to copy to `base.md`
- If user has provided GitHub remote URL by this point: add `origin` and push; otherwise document the exact git commands and leave a PROGRESS note `blocked` on remote until URL exists

## Out of scope

- Production hardening
- Real CV content (unless user already dropped files in `data/cv/`)

## Requirements

1. Smoke script exits non-zero on failure.
2. README quick start is ≤15 steps and accurate.
3. Do not force-push; do not commit secrets.

## Acceptance criteria

- [ ] `scripts/smoke.sh` passes on a clean machine with Docker.
- [ ] README points agents to `PROGRESS.md`.
- [ ] Remote: either pushed, or clearly listed under Blockers in `PROGRESS.md`.

## Files to create/touch

- `README.md`
- `scripts/seed_demo.py`
- `scripts/smoke.sh`
- `PROGRESS.md` (final notes)

## Handoff

Mark SPEC-15 `done`. Product v1 scaffold complete — waiting on user CV files + GitHub remote if still missing.
