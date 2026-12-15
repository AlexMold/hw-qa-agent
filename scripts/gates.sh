#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY_DIR="$ROOT/backend/.venv/bin"
WEB_BIN="$ROOT/web/node_modules/.bin"
# Dev-only secret so gates that import the app boot (R3.S3 fail-fast). Production uses env.
export JWT_SECRET="${JWT_SECRET:-dev-backend-test-secret-0123456789abcdef}"
export DEMO_PASSWORD="${DEMO_PASSWORD:-dev-test-password}"
GITLEAKS="${GITLEAKS:-}"
if [ -z "$GITLEAKS" ]; then
  if command -v gitleaks >/dev/null 2>&1; then
    GITLEAKS="$(command -v gitleaks)"
  else
    GITLEAKS="$ROOT/.tools/gitleaks"
  fi
fi

if [ ! -x "$PY_DIR/ruff" ] || [ ! -x "$WEB_BIN/eslint" ]; then
  echo "dependencies missing: run (cd backend && uv sync --extra dev) and (cd web && npm ci)"
  exit 1
fi

TMP="$ROOT/var/gate-tmp"
rm -rf "$TMP"
mkdir -p "$TMP"

CURRENT_FILE=""
CURRENT_BACKUP=""
INJECTED_NEW=""
cleanup() {
  if [ -n "$CURRENT_FILE" ] && [ -n "$CURRENT_BACKUP" ] && [ -f "$CURRENT_BACKUP" ]; then
    cp "$CURRENT_BACKUP" "$CURRENT_FILE"
  fi
  if [ -n "$INJECTED_NEW" ]; then
    rm -f "$INJECTED_NEW"
  fi
  rm -rf "$TMP"
}
trap cleanup EXIT

backup_file() {
  cp "$1" "$TMP/backup"
  CURRENT_FILE="$1"
  CURRENT_BACKUP="$TMP/backup"
}

restore_file() {
  if [ -n "$CURRENT_FILE" ] && [ -n "$CURRENT_BACKUP" ]; then
    cp "$CURRENT_BACKUP" "$CURRENT_FILE"
  fi
  CURRENT_FILE=""
  CURRENT_BACKUP=""
  INJECTED_NEW=""
}

run_gate() {
  local name="$1" dir="$2" cmd="$3"
  echo "== gate: $name =="
  if ! ( cd "$dir" && bash -o pipefail -c "$cmd" ); then
    echo "GATE FAILED: $name"
    exit 1
  fi
}

run_expect_fail() {
  local name="$1" dir="$2" cmd="$3"
  local rc=0
  ( cd "$dir" && bash -o pipefail -c "$cmd" ) >"$TMP/neg.out" 2>&1 || rc=$?
  if [ "$rc" -eq 0 ]; then
    echo "NEGATIVE SMOKE FAILED: $name did not fail"
    cat "$TMP/neg.out"
    exit 1
  fi
  echo "negative smoke ok: $name (exit $rc)"
}

run_hadolint() {
  local file="$1"
  if command -v hadolint >/dev/null 2>&1 && hadolint --version >/dev/null 2>&1; then
    hadolint "$file"
  else
    local rel="${file#"$ROOT"/}"
    docker run --rm --volume "$ROOT:/repo:ro" hadolint/hadolint:v2.12.0 hadolint "/repo/$rel"
  fi
}

HADOLINT_CMD="docker run --rm --volume \"$ROOT:/repo:ro\" hadolint/hadolint:v2.12.0 hadolint /repo/backend/Dockerfile"
if command -v hadolint >/dev/null 2>&1 && hadolint --version >/dev/null 2>&1; then
  HADOLINT_CMD="hadolint backend/Dockerfile"
fi

START=$(date +%s)

run_gate ruff "$ROOT/backend" "\"$PY_DIR/ruff\" check ."
run_gate mypy "$ROOT/backend" "\"$PY_DIR/mypy\" ."
run_gate pytest "$ROOT/backend" "\"$PY_DIR/pytest\" -v"
rm -rf "$ROOT/backend/.import_linter_cache"
run_gate import-linter "$ROOT/backend" "\"$PY_DIR/lint-imports\""
run_gate eslint "$ROOT/web" "\"$WEB_BIN/eslint\" ."
run_gate tsc "$ROOT/web" "\"$WEB_BIN/tsc\" --noEmit"
run_gate vitest "$ROOT/web" "\"$WEB_BIN/vitest\" run"
run_gate dependency-cruiser "$ROOT/web" "\"$WEB_BIN/depcruise\" src --config .dependency-cruiser.cjs"
run_gate openapi-drift "$ROOT" "bash scripts/check-openapi-drift.sh"
run_gate gitleaks "$ROOT" "\"$GITLEAKS\" detect --no-git -c gitleaks.toml --redact"
echo "== gate: hadolint =="
if ! run_hadolint "$ROOT/backend/Dockerfile"; then
  echo "GATE FAILED: hadolint"
  exit 1
fi

# Negative smoke: one injected violation per gate, expect non-zero, then revert.
backup_file "$ROOT/backend/src/taxdome_qa/main.py"
printf '\nimport os\n' >> "$ROOT/backend/src/taxdome_qa/main.py"
run_expect_fail ruff "$ROOT/backend" "\"$PY_DIR/ruff\" check ."
restore_file

INJECTED_NEW="$ROOT/backend/src/taxdome_qa/_neg_smoke.py"
printf 'bad: int = "not an int"\n' > "$INJECTED_NEW"
run_expect_fail mypy "$ROOT/backend" "\"$PY_DIR/mypy\" ."
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

INJECTED_NEW="$ROOT/backend/tests/test_neg_smoke.py"
printf 'def test_neg() -> None:\n    assert False\n' > "$INJECTED_NEW"
run_expect_fail pytest "$ROOT/backend" "\"$PY_DIR/pytest\""
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

backup_file "$ROOT/backend/src/taxdome_qa/store/__init__.py"
printf '\nfrom taxdome_qa.api import router  # noqa: F401\n' >> "$ROOT/backend/src/taxdome_qa/store/__init__.py"
rm -rf "$ROOT/backend/.import_linter_cache"
run_expect_fail import-linter "$ROOT/backend" "\"$PY_DIR/lint-imports\""
restore_file

INJECTED_NEW="$ROOT/web/src/neg_smoke.ts"
printf 'const unused = 1;\n' > "$INJECTED_NEW"
run_expect_fail eslint "$ROOT/web" "\"$WEB_BIN/eslint\" ."
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

INJECTED_NEW="$ROOT/web/src/neg_smoke.ts"
printf 'export const bad: number = "not a number";\n' > "$INJECTED_NEW"
run_expect_fail tsc "$ROOT/web" "\"$WEB_BIN/tsc\" --noEmit"
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

INJECTED_NEW="$ROOT/web/src/neg_smoke.test.ts"
printf 'import { expect, it } from "vitest";\nit("fails", () => { expect(1).toBe(2); });\n' > "$INJECTED_NEW"
run_expect_fail vitest "$ROOT/web" "\"$WEB_BIN/vitest\" run"
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

INJECTED_NEW="$ROOT/web/src/neg_smoke.ts"
printf 'import "../../backend/src/taxdome_qa/main";\n' > "$INJECTED_NEW"
run_expect_fail dependency-cruiser "$ROOT/web" "\"$WEB_BIN/depcruise\" src --config .dependency-cruiser.cjs"
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

backup_file "$ROOT/contracts/openapi.json"
printf '\n' >> "$ROOT/contracts/openapi.json"
run_expect_fail openapi-drift "$ROOT" "bash scripts/check-openapi-drift.sh"
restore_file

backup_file "$ROOT/web/src/api/generated/schema.ts"
printf '// drift\n' >> "$ROOT/web/src/api/generated/schema.ts"
run_expect_fail openapi-drift "$ROOT" "bash scripts/check-openapi-drift.sh"
restore_file

INJECTED_NEW="$ROOT/neg_smoke_secret.txt"
python3 - "$INJECTED_NEW" <<'PY'
import sys

with open(sys.argv[1], "w", encoding="utf-8") as fh:
    fh.write("TOKEN=ghp_" + "aB3dE5fG7hI9jK1lM2nO4pQ6rS8tU0vW1xY2z" + "\n")
PY
run_expect_fail gitleaks "$ROOT" "\"$GITLEAKS\" detect --no-git -c gitleaks.toml --redact"
rm -f "$INJECTED_NEW"
INJECTED_NEW=""

backup_file "$ROOT/backend/Dockerfile"
printf '\nRUN cd /tmp\n' >> "$ROOT/backend/Dockerfile"
run_expect_fail hadolint "$ROOT" "$HADOLINT_CMD"
restore_file

ELAPSED=$(( $(date +%s) - START ))
if [ "$ELAPSED" -ge 60 ]; then
  echo "GATE SUITE TOO SLOW: ${ELAPSED}s (>=60s)"
  exit 1
fi
echo "gate suite ok: 11 gates + negative smokes in ${ELAPSED}s (<60s)"
