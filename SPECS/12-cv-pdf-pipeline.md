# SPEC-12 — Markdown CV → ATS PDF pipeline

## Goal

Deterministic renderer: Markdown in → ATS-friendly PDF out (no LLM in this component).

## Dependencies

- SPEC-06 done

## In scope

- Library choice: **WeasyPrint** (HTML/CSS from Markdown) **or** Pandoc — prefer WeasyPrint with a simple HTML template for control
- CLI or Python function: `render_cv_pdf(md_path, pdf_path)`
- Base CSS: single column, standard fonts (e.g. Liberation/DejaVu), no icons-as-text, selectable text, good for ATS
- Example `data/cv/base.example.md` committed (fake persona — not the user's real CV)
- Unit/smoke: render example md to a temp pdf successfully in container or CI script
- Same renderer used for cover letters (shorter md)

## Out of scope

- LLM rewriting of content (SPEC-13 / Cursor)
- Frontend preview

## Requirements

1. System deps for WeasyPrint documented in Dockerfile (`api` or a shared image).
2. Function lives in `backend/app/services/pdf_render.py` (or a module both the API and MCP can import) — **one shared place**. Cursor writes the Markdown; this function only renders it.
3. Fail loudly if input md missing.

## Acceptance criteria

- [ ] Rendering `base.example.md` produces a non-empty PDF.
- [ ] PDF text is extractable (not a single image).
- [ ] Documented command to render locally.

## Files to create/touch

- `backend/app/services/pdf_render.py` (+ template/css)
- `data/cv/base.example.md`
- Dockerfile dependency updates
- `scripts/render-example-cv.sh`

## Handoff

Mark SPEC-12 `done`. Next: SPEC-13.
