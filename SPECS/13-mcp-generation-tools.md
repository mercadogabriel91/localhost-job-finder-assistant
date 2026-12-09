# SPEC-13 — MCP tools: CV / cover generation

## Goal

Tools for Cursor to pull pending applications, save rewritten Markdown it produced, render PDFs, and mark applications `ready`.

## Dependencies

- SPEC-11 done
- SPEC-12 done

## In scope

### Tools

1. **`list_pending_generations`**
   - Returns applications with `status=pending_generation` + job title/company/description + `needs_cover_letter`

2. **`get_application_context`**
   - Args: `application_id`
   - Returns job JD text, base CV markdown, skill_profile, needs_cover_letter

3. **`save_generated_documents`**
   - Args: `application_id`, `cv_markdown`, optional `cover_markdown`
   - Writes files under `data/applications/<id>/`
   - Runs PDF renderer for cv (+ cover if provided / required)
   - PATCHes application paths and sets `status=ready` (or `failed` with notes on render error)
   - **Important:** This tool stores Markdown supplied by Cursor. Cursor is the LLM; the tool must not call external LLM APIs.

### Tool description rules (for the model)

- Never add skills/years not present in base CV.
- Mirror JD keywords only where truthful.
- Keep one-page CV when possible.

## Out of scope

- Automatic HiringCafe apply
- Email

## Requirements

1. Directory created per application id.
2. Relative paths stored in DB match SPEC-06.
3. Partial failure: if PDF fails, status `failed` and error in `notes`.

## Acceptance criteria

- [ ] Pending application → save md → pdf exists → status `ready`.
- [ ] File download API serves the new PDF.
- [ ] Cover letter only written when provided / required.

## Files to create/touch

- `mcp_server/tools/generation.py`
- glue in artifact + pdf services

## Handoff

Mark SPEC-13 `done`. Next: SPEC-14.
