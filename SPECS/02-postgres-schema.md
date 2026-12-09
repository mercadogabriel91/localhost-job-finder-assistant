# SPEC-02 — Postgres schema + migrations

## Goal

Define and apply the v1 relational schema for jobs, swipe decisions, applications, and skill profile metadata.

## Dependencies

- SPEC-01 done

## In scope

- Migration tool: **Alembic** (preferred) or plain SQL migrations under `backend/migrations/` — pick Alembic and stick with it.
- Tables:

### `jobs`
- `id` UUID PK
- `source` TEXT (e.g. `hiringcafe`, `remotive`, `manual`)
- `external_id` TEXT NOT NULL
- `title` TEXT NOT NULL
- `company` TEXT
- `location` TEXT
- `is_remote` BOOLEAN
- `apply_url` TEXT
- `description_text` TEXT
- `description_html` TEXT NULL
- `raw_json` JSONB NULL
- `match_score` NUMERIC(4,3) NULL  -- 0.000–1.000
- `match_rationale` TEXT NULL
- `status` TEXT NOT NULL  -- `ingested` | `queued` | `rejected` | `shortlisted` | `archived`
- `created_at`, `updated_at` timestamptz
- UNIQUE(`source`, `external_id`)

### `swipe_decisions`
- `id` UUID PK
- `job_id` UUID FK → jobs UNIQUE
- `decision` TEXT NOT NULL  -- `yes` | `no`
- `decided_at` timestamptz

### `applications`
- `id` UUID PK
- `job_id` UUID FK → jobs UNIQUE
- `status` TEXT NOT NULL  -- `pending_generation` | `ready` | `applied` | `failed`
- `cv_md_path` TEXT NULL
- `cv_pdf_path` TEXT NULL
- `cover_md_path` TEXT NULL
- `cover_pdf_path` TEXT NULL
- `needs_cover_letter` BOOLEAN NOT NULL DEFAULT false
- `notes` TEXT NULL
- `created_at`, `updated_at` timestamptz

### `skill_profile`
- `id` UUID PK
- `version` INT NOT NULL
- `cv_md_path` TEXT NOT NULL  -- e.g. `data/cv/base.md`
- `skills_json` JSONB NOT NULL  -- structured inventory Cursor maintains
- `created_at` timestamptz

## Out of scope

- API endpoints
- Seed data (SPEC-15)

## Requirements

1. Migrations run cleanly against empty Postgres from compose.
2. Indexes on `jobs(status)`, `jobs(match_score)`, `applications(status)`.
3. Document how to migrate in `backend/README.md` (short).

## Acceptance criteria

- [ ] `docker compose up -d db` + migrate creates all tables.
- [ ] Re-running migrate is a no-op.
- [ ] Schema matches the columns above (names may use SQLAlchemy conventions but semantics identical).

## Files to create/touch

- `backend/` Python package init + Alembic config
- `backend/alembic/` or `backend/migrations/`
- `backend/README.md`

## Handoff

Mark SPEC-02 `done`. Next: SPEC-03.
