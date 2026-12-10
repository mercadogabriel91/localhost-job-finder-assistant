#!/usr/bin/env bash
# Host-run entrypoint for the local job-swipe MCP server (stdio).
# Cursor should spawn the same command; this script is for manual checks.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/mcp_server"

if [[ -f "$ROOT/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$ROOT/.env"
  set +a
fi

export API_BASE_URL="${API_BASE_URL:-http://localhost:8000}"

exec uv run python -m mcp_server
