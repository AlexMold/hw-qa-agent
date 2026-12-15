#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$ROOT/backend/.venv/bin/python"
export JWT_SECRET="${JWT_SECRET:-dev-backend-test-secret-0123456789abcdef}"
export DEMO_PASSWORD="${DEMO_PASSWORD:-dev-test-password}"
mkdir -p "$ROOT/var"
TMP="$(mktemp -d "$ROOT/var/drift.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

status=0

(
  cd "$ROOT/backend"
  "$PY" - "$TMP/openapi.json" <<'PY'
import json
import sys
from taxdome_qa.main import app

with open(sys.argv[1], "w", encoding="utf-8") as fh:
    fh.write(json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n")
PY
)

if ! cmp -s "$ROOT/contracts/openapi.json" "$TMP/openapi.json"; then
  echo "openapi drift: contracts/openapi.json is stale"
  diff -u "$ROOT/contracts/openapi.json" "$TMP/openapi.json" | head -40 || true
  status=1
fi

(
  cd "$ROOT/web"
  ./node_modules/.bin/openapi-typescript "$ROOT/contracts/openapi.json" -o "$TMP/schema.ts" >/dev/null
)

if ! cmp -s "$ROOT/web/src/api/generated/schema.ts" "$TMP/schema.ts"; then
  echo "openapi drift: web/src/api/generated/schema.ts is stale"
  diff -u "$ROOT/web/src/api/generated/schema.ts" "$TMP/schema.ts" | head -40 || true
  status=1
fi

if [ "$status" -ne 0 ]; then
  exit 1
fi
echo "openapi drift ok: snapshot and schema.ts match"
