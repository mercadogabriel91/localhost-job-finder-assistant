#!/usr/bin/env bash
# SPEC-12 smoke: render data/cv/base.example.md → temp PDF and verify extractable text.
#
# Usage (from repo root):
#   ./scripts/render-example-cv.sh
#
# Prefers the api Docker image (WeasyPrint system libs). Falls back to host
# `uv run` under backend/ if docker is unavailable.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MD="$ROOT/data/cv/base.example.md"
OUT_DIR="${TMPDIR:-/tmp}/jobswipe-pdf-smoke"
PDF="$OUT_DIR/base.example.pdf"

mkdir -p "$OUT_DIR"

if [[ ! -f "$MD" ]]; then
  echo "error: missing example CV: $MD" >&2
  exit 1
fi

render_host() {
  echo "Rendering on host (backend uv)…"
  (
    cd "$ROOT/backend"
    uv run python -m app.services.pdf_render "$MD" "$PDF"
  )
}

render_docker() {
  echo "Rendering via Docker (api image)…"
  # Mount repo so example md + output are visible; run one-shot render.
  docker compose -f "$ROOT/docker-compose.yml" build api
  docker compose -f "$ROOT/docker-compose.yml" run --rm --no-deps \
    -v "$ROOT/data:/data:ro" \
    -v "$OUT_DIR:/out" \
    api \
    uv run python -m app.services.pdf_render /data/cv/base.example.md /out/base.example.pdf
}

if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
  render_docker
else
  echo "Docker unavailable; trying host WeasyPrint…"
  render_host
fi

if [[ ! -s "$PDF" ]]; then
  echo "FAIL: PDF missing or empty: $PDF" >&2
  exit 1
fi

SIZE="$(wc -c < "$PDF" | tr -d ' ')"
echo "PDF bytes: $SIZE"

# Extract text (must not be a single image / empty).
TEXT="$(
  cd "$ROOT/backend"
  uv run python - <<PY
from pathlib import Path
from pypdf import PdfReader

pdf = Path("$PDF")
reader = PdfReader(str(pdf))
text = "\\n".join((page.extract_text() or "") for page in reader.pages)
print(text)
PY
)"

if ! grep -qi "Alex Rivera" <<<"$TEXT"; then
  echo "FAIL: expected name not found in extracted PDF text" >&2
  echo "--- extracted ---" >&2
  echo "$TEXT" >&2
  exit 1
fi

if ! grep -q "Location:" <<<"$TEXT" || ! grep -q "Email:" <<<"$TEXT"; then
  echo "FAIL: contact block was not stacked into labeled lines" >&2
  echo "--- extracted ---" >&2
  echo "$TEXT" >&2
  exit 1
fi

PAGES="$(
  cd "$ROOT/backend"
  uv run python - <<PY
from pypdf import PdfReader
print(len(PdfReader("$PDF").pages))
PY
)"
if [[ "$PAGES" != "1" ]]; then
  echo "FAIL: example CV should stay on one page, got $PAGES" >&2
  exit 1
fi

echo "OK: rendered $PDF (1 page, extractable name and labeled contact)"
echo "$PDF"
