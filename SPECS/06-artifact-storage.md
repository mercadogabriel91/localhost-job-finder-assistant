# SPEC-06 — Local artifact storage + file serving

## Goal

Define on-disk layout for CV/cover artifacts and HTTP endpoints to download them for the UI.

## Dependencies

- SPEC-05 done

## In scope

- Layout under repo `data/`:
  ```text
  data/
    cv/
      base.md                 # user-supplied source of truth
      base.screenshot.png     # optional reference (gitignored)
    applications/
      <application_id>/
        cv.md
        cv.pdf
        cover.md              # optional
        cover.pdf             # optional
  ```
- Config setting `DATA_DIR` (default `/data` in container, `./data` bind-mounted)
- Helper module to resolve/safe-join paths (no path traversal)
- `GET /api/applications/{id}/files/{kind}` where `kind` ∈ `cv_pdf|cv_md|cover_pdf|cover_md`
- Return 404 if path null or file missing
- Bind-mount `./data` into `api` (and later MCP) in compose

## Out of scope

- PDF rendering (SPEC-12)
- MCP generation tools (SPEC-13)

## Requirements

1. Paths stored in DB are relative to `DATA_DIR` (portable) **or** clearly documented absolute-in-container paths — prefer **relative** paths like `applications/<id>/cv.pdf`.
2. File responses use correct media types.
3. README note: user places `data/cv/base.md` manually.

## Acceptance criteria

- [ ] Creating a dummy file at the expected path and setting `cv_pdf_path` allows download via API.
- [ ] Requesting `../` traversal is rejected.
- [ ] `data/` contents (except `.gitkeep` / examples) remain gitignored.

## Files to create/touch

- `backend/app/services/artifacts.py`
- `backend/app/routers/files.py` (or under applications)
- `docker-compose.yml` volume mounts
- `data/**/.gitkeep`

## Handoff

Mark SPEC-06 `done`. Next default: SPEC-07 (if not done) or SPEC-08.
