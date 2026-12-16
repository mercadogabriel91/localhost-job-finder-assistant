# Security — what must never be committed

This repo is personal job-search tooling. Treat anything identifying or credential-like as **local-only**.

## Never commit

| Category | Examples |
|----------|----------|
| Env / secrets | `.env`, `CURSOR_API_KEY`, DB passwords, tokens, private keys |
| Real CV | `data/cv/base.md`, screenshots, exported PDF/DOCX of your CV |
| Application packets | Anything under `data/applications/` (tailored CVs, cover letters, PDFs) |
| Local Cursor MCP config | `.cursor/mcp.json` (use `*.example` only) |
| DB dumps | `*.dump`, `*.sql.gz`, compose volume data |

## Safe to commit

- `.env.example` with **placeholder** values only (`postgres` / `changeme` / empty)
- `data/cv/base.example.md` with a **fictional** persona
- Specs, docs, source code, Dockerfiles
- `docs/cursor-mcp.example.json` with no tokens

## `CURSOR_API_KEY`

- Create once at [Cursor Dashboard → Integrations](https://cursor.com/dashboard/integrations).
- Store **only** in gitignored `.env`. `.env.example` keeps an empty placeholder.
- The FastAPI process loads it via settings for Cursor SDK generation. Do **not** put it in `.cursor/mcp.json`, example JSON, Dockerfiles, source defaults, or docs as a real value.
- If leaked: rotate the key in the dashboard; scrub git if it was committed (ask before history rewrite).

## Agent rules

1. Before every commit: run `git status` and `git diff --cached`; reject anything under Never commit.
2. Prefer writing secrets only into gitignored paths.
3. If a secret is accidentally staged, `git restore --staged <file>` — if already committed, stop and tell the user (history rewrite needs explicit approval).
4. Do not paste the user’s real CV, phone, address, email, or `CURSOR_API_KEY` into docs/specs/README/chat.

## Quick check before push

```bash
git status
git diff --cached
# Fail if any of these appear in staged paths:
#   .env  data/cv/base.md  data/applications/  *.pem  credentials.json
```
