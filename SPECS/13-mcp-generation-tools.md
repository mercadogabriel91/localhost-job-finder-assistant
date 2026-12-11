# SPEC-13 — CV / cover generation via Cursor SDK

## Goal

A yes-swipe produces an ATS CV (and a cover letter when requested) with no paste and no chat you have to open.

The backend starts **one new Cursor SDK agent per application** (`Agent.prompt`). That run is discarded when it finishes. The next job is a different agent, so context does not accumulate. The model is Cursor's, billed to the Cursor plan. No OpenAI/Anthropic key.

## Dependencies

- SPEC-05 done (yes-swipe already creates `pending_generation`)
- SPEC-11 done (local MCP can reach the API)
- SPEC-12 done (Markdown → PDF)

Do not rebuild the swipe API. After the swipe transaction commits, enqueue generation.

## How the bridge works

1. `POST /api/swipe` with `yes` returns immediately (`pending_generation`).
2. A background task calls Python `cursor-sdk` `Agent.prompt(...)` with:
   - `api_key` from `CURSOR_API_KEY` (create once at [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations); store only in `.env`)
   - `model` from `CURSOR_MODEL` (default `composer-2.5`), with the SDK param `fast=false`. A bare `composer-2.5` id resolves to the fast variant, which is about 6× the token price. Standard is the intended balance for this short rewrite. Do not use `auto` (the router can change model per job).
   - `local` cwd = repo root
   - this repo's local MCP server attached inline (stdio)
   - a short prompt: application id, "call `get_application_context` once, rewrite, call `save_generated_documents`, stop"
3. The agent calls MCP. MCP reads the JD and `data/cv/base.md` and later writes the files. The user never pastes either.
4. The SDK call is not resumed and the agent is closed (`Agent.prompt` disposes itself).

`CURSOR_API_KEY` is a Cursor user key. Docs say SDK runs use the same pricing and pools as IDE runs, billed to that user. It is not a second vendor subscription. Heavy use can still consume the plan's included usage.

## In scope

### MCP tools the SDK agent calls

1. **`get_application_context`**
   - Args: `application_id` (exactly one).
   - Returns that job's title, company, description, `needs_cover_letter`, and the contents of `data/cv/base.md`.

2. **`save_generated_documents`**
   - Args: `application_id`, `cv_markdown`, optional `cover_markdown`.
   - Writes `data/applications/<id>/cv.md` and, when a cover letter was requested, `cover.md`.
   - Renders PDFs with the SPEC-12 renderer.
   - Stores relative paths and sets `status=ready`, or `failed` with the error in `notes`.
   - Does not call any other model. It stores the Markdown the Cursor agent produced.

`list_pending_generations` is optional and must return summaries only (no JD bodies).

### Tool description rules

- This run handles exactly one application id.
- Never add skills, employers, dates, or years that are not in the base CV.
- Mirror JD keywords only where the base CV already supports them.
- Keep a one-page CV when possible.
- Write a cover letter only when `needs_cover_letter` is true.

### Failures and retry

- Missing `CURSOR_API_KEY`, missing `base.md`, or an SDK error: set that application to `failed` and put the reason in `notes`. Do not roll back the swipe.
- `POST /api/applications/{id}/generate` runs the same one-shot path again for `pending_generation` or `failed`.

### UI

- Applied gallery polls while any visible row is `pending_generation`, then stops. The user sees the PDF link without reloading.

## Out of scope

- OpenAI, Anthropic, or other vendor chat APIs
- Resuming an agent or generating two applications in one `prompt`
- Cloud SDK runtime (local only)
- Auto-submit to the employer

## Requirements

1. Swipe HTTP response does not wait for the agent.
2. Two yes-swipes start two `Agent.prompt` calls. Neither prompt includes the other job's description.
3. `CURSOR_API_KEY` appears in `.env.example` as an empty placeholder only.

## Acceptance criteria

- [ ] Yes-swipe returns immediately, then the application becomes `ready` with a non-empty `cv.pdf` without anyone pasting text into a chat.
- [ ] Cover files exist only when the swipe asked for a cover letter.
- [ ] A second job does not reuse the first agent.
- [ ] SDK or render failure sets `failed` + `notes`, and `POST .../generate` can retry.
- [ ] Applied page shows the new PDF link without a full browser reload.

## Files to create/touch

- `mcp_server` generation tools
- `backend` dependency `cursor-sdk`
- `backend/app/services/generation.py` (starts `Agent.prompt`)
- swipe service: enqueue after commit
- retry route on applications
- Applied page polling
- `.env.example` placeholders

## Handoff

Mark SPEC-13 `done`. Next: SPEC-14.
