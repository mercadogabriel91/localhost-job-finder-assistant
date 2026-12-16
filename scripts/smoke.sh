#!/usr/bin/env bash
# End-to-end smoke: compose up → migrate → health → seed demo → queue non-empty.
#
# Usage (from repo root):
#   ./scripts/smoke.sh
#
# Requires Docker. Exits non-zero on any failure.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

API_PORT="${API_PORT:-8000}"
API_BASE_URL="${API_BASE_URL:-http://localhost:${API_PORT}}"
COMPOSE=(docker compose -f "$ROOT/docker-compose.yml")
READY_URL="${API_BASE_URL}/ready"
HEALTH_URL="${API_BASE_URL}/health"
QUEUE_URL="${API_BASE_URL}/api/jobs/queue?limit=20"
MAX_WAIT_SECS="${SMOKE_WAIT_SECS:-120}"

die() {
  echo "FAIL: $*" >&2
  exit 1
}

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "missing command: $1"
}

need_cmd docker
need_cmd python3
need_cmd curl
docker info >/dev/null 2>&1 || die "Docker daemon not reachable"

if [[ ! -f "$ROOT/.env" ]]; then
  echo "No .env — copying .env.example"
  cp "$ROOT/.env.example" "$ROOT/.env"
fi

# Load ports / API URL overrides from .env without exporting secrets into the log.
set -a
# shellcheck disable=SC1091
source "$ROOT/.env"
set +a
API_PORT="${API_PORT:-8000}"
API_BASE_URL="${API_BASE_URL:-http://localhost:${API_PORT}}"
READY_URL="${API_BASE_URL}/ready"
HEALTH_URL="${API_BASE_URL}/health"
QUEUE_URL="${API_BASE_URL}/api/jobs/queue?limit=20"

echo "==> docker compose up --build -d"
"${COMPOSE[@]}" up --build -d

echo "==> waiting for ${READY_URL} (up to ${MAX_WAIT_SECS}s)"
deadline=$((SECONDS + MAX_WAIT_SECS))
ready=0
while (( SECONDS < deadline )); do
  if curl -sf "$READY_URL" >/dev/null 2>&1; then
    ready=1
    break
  fi
  sleep 2
done
(( ready == 1 )) || die "API not ready at ${READY_URL}"

echo "==> alembic upgrade head (via api container)"
"${COMPOSE[@]}" exec -T api uv run alembic upgrade head

# Re-check after migrate (schema may have been empty on first boot).
curl -sf "$READY_URL" >/dev/null || die "ready check failed after migrate"
curl -sf "$HEALTH_URL" | grep -q '"status":"ok"' || die "health check failed"

echo "==> seed demo jobs"
API_BASE_URL="$API_BASE_URL" python3 "$ROOT/scripts/seed_demo.py"

echo "==> assert swipe queue non-empty"
queue_json="$(curl -sf "$QUEUE_URL")" || die "GET /api/jobs/queue failed"
count="$(
  python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d.get("items") or []))' <<<"$queue_json"
)"
(( count > 0 )) || die "queue empty after seed (expected ≥1 job with score ≥ MATCH_THRESHOLD)"
echo "queue items: ${count}"

echo "OK: smoke passed (health + migrate + seed + queue=${count})"
