#!/usr/bin/env bash
# Single entrypoint for daily use: Docker db+web, host FastAPI (Cursor SDK generation).
#
# Usage (from repo root):
#   ./scripts/start.sh
#   ./scripts/start.sh down
#
# Foreground: uvicorn logs stream here. Ctrl+C stops the API only.
# Use `./scripts/start.sh down` to stop db + web too.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

COMPOSE=(docker compose -f "$ROOT/docker-compose.yml")
API_PORT="${API_PORT:-8000}"
MODE="${1:-up}"

die() {
  echo "FAIL: $*" >&2
  exit 1
}

need_cmd() {
  command -v "$1" >/dev/null 2>&1 || die "missing command: $1"
}

load_env() {
  if [[ ! -f "$ROOT/.env" ]]; then
    echo "No .env — copying .env.example"
    cp "$ROOT/.env.example" "$ROOT/.env"
  fi
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
  API_PORT="${API_PORT:-8000}"
  # Host-run overrides: absolute paths so generation finds mcp_server + CV.
  export DATA_DIR="${DATA_DIR:-$ROOT/data}"
  # If .env still has the relative compose-oriented path, force repo data/.
  case "$DATA_DIR" in
    /data|../data|./data) export DATA_DIR="$ROOT/data" ;;
  esac
  if [[ "$DATA_DIR" != /* ]]; then
    export DATA_DIR="$ROOT/$DATA_DIR"
  fi
  export REPO_ROOT="${REPO_ROOT:-$ROOT}"
  [[ -z "${REPO_ROOT}" ]] && export REPO_ROOT="$ROOT"
  export API_BASE_URL="${API_BASE_URL:-http://localhost:${API_PORT}}"
  export DATABASE_URL="${DATABASE_URL:-postgresql://postgres:changeme@localhost:${POSTGRES_PORT:-5433}/jobswipe}"
}

cmd_down() {
  need_cmd docker
  echo "==> stopping compose services (db web api)"
  "${COMPOSE[@]}" stop db web api 2>/dev/null || true
  # Best-effort: free host uvicorn if still bound (ignore if none).
  if command -v lsof >/dev/null 2>&1; then
    pids="$(lsof -tiTCP:"$API_PORT" -sTCP:LISTEN 2>/dev/null || true)"
    if [[ -n "${pids}" ]]; then
      echo "==> stopping host process(es) on :${API_PORT}"
      # shellcheck disable=SC2086
      kill $pids 2>/dev/null || true
    fi
  fi
  echo "OK: stack stopped"
}

cmd_up() {
  need_cmd docker
  need_cmd uv
  docker info >/dev/null 2>&1 || die "Docker daemon not reachable"
  load_env

  if [[ ! -f "$ROOT/data/cv/base.md" ]]; then
    echo "NOTE: data/cv/base.md missing — copy from base.example.md before generating CVs"
  fi
  if [[ -z "${CURSOR_API_KEY:-}" ]]; then
    echo "NOTE: CURSOR_API_KEY empty in .env — swipe works; generation will fail until set"
  fi

  echo "==> docker compose up -d db web (API stays on host for Cursor SDK)"
  "${COMPOSE[@]}" up -d --build db web
  "${COMPOSE[@]}" stop api 2>/dev/null || true

  echo "==> waiting for Postgres"
  deadline=$((SECONDS + 90))
  while (( SECONDS < deadline )); do
    if "${COMPOSE[@]}" exec -T db pg_isready -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-jobswipe}" >/dev/null 2>&1; then
      break
    fi
    sleep 1
  done
  "${COMPOSE[@]}" exec -T db pg_isready -U "${POSTGRES_USER:-postgres}" -d "${POSTGRES_DB:-jobswipe}" >/dev/null \
    || die "Postgres not ready"

  echo "==> alembic upgrade head"
  (
    cd "$ROOT/backend"
    uv run alembic upgrade head
  )

  echo "==> host API on :${API_PORT} (Ctrl+C stops API only; ./scripts/start.sh down stops Docker too)"
  echo "    UI  http://localhost:${WEB_PORT:-5173}"
  echo "    API http://localhost:${API_PORT}/health"
  cd "$ROOT/backend"
  exec uv run uvicorn app.main:app --reload --host 127.0.0.1 --port "$API_PORT"
}

case "$MODE" in
  up|start|"")
    cmd_up
    ;;
  down|stop)
    load_env
    cmd_down
    ;;
  *)
    echo "Usage: $0 [up|down]" >&2
    exit 2
    ;;
esac
