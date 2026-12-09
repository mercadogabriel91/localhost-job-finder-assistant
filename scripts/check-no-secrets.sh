#!/usr/bin/env bash
# Fail if staged (or listed) paths look sensitive.
set -euo pipefail
cd "$(dirname "$0")/.."

mode="${1:-staged}"

if [[ "$mode" == "staged" ]]; then
  files=$(git diff --cached --name-only --diff-filter=ACM || true)
else
  files=$(git ls-files -c -o --exclude-standard || true)
fi

if [[ -z "${files}" ]]; then
  echo "check-no-secrets: no files to check ($mode)"
  exit 0
fi

bad=0
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  case "$f" in
    .env.example|.env.*.example|.cursor/mcp.json.example|data/cv/base.example.md|data/cv/.gitkeep|data/applications/.gitkeep)
      continue
      ;;
  esac
  case "$f" in
    .env|.env.*|*/.env|*/.env.*|data/cv/base.md|data/cv/*screenshot*|data/cv/*.pdf|data/cv/*.docx|data/applications/*|credentials.json|*/credentials.json|*.pem|*.key|*.p12|*.pfx|id_rsa|id_ed25519|*/id_rsa|*/id_ed25519|.cursor/mcp.json|*/.cursor/mcp.json)
      echo "SENSITIVE PATH STAGED/PRESENT: $f"
      bad=1
      ;;
  esac
done <<EOF
$files
EOF

if [[ "$bad" -ne 0 ]]; then
  echo "Refusing to proceed. See docs/security.md"
  exit 1
fi

count=$(printf '%s\n' "$files" | sed '/^$/d' | wc -l | tr -d ' ')
echo "check-no-secrets: ok ($mode, ${count} files)"
