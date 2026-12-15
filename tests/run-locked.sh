#!/bin/sh
# Serial locked-suite runner (test-lock.json serialCommand).
# Usage: sh tests/run-locked.sh [repo-relative locked test paths...]
# No args = the full locked suite. Support files (conftest/harness/config/
# fixtures) are accepted and ignored. Exit 0 = PASS.
# Serial inside: pytest one process, Playwright --workers=1, one app lifecycle.
set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT" || exit 2
PYTEST=backend/.venv/bin/pytest
PY=backend/.venv/bin/python
mkdir -p var

if [ $# -eq 0 ]; then
  # shellcheck disable=SC2046
  set -- $(ls tests/backend/test_*.py tests/cli/test_*.py web/e2e/*.e2e.ts 2>/dev/null)
fi

PY_PATHS=""
PW_PATHS=""
for p in "$@"; do
  case "$p" in
    web/e2e/*.e2e.ts) PW_PATHS="$PW_PATHS $p" ;;
    tests/backend/test_*.py|tests/cli/test_*.py) PY_PATHS="$PY_PATHS $p" ;;
    *) ;; # harness/support file - not directly runnable
  esac
done

RC=0
if [ -n "$PY_PATHS" ]; then
  # shellcheck disable=SC2086
  "$PYTEST" $PY_PATHS -q -p no:cacheprovider || RC=1
fi

if [ -n "$PW_PATHS" ]; then
  # One app lifecycle for the UI: mock Workers AI + real backend (uvicorn 8000);
  # vite dev (5173) is booted by the Playwright webServer config.
  "$PY" tests/harness.py --serve >var/locked-ui-backend.log 2>&1 &
  BPID=$!
  i=0
  while [ "$i" -lt 40 ]; do
    if curl -sf http://127.0.0.1:8000/health >/dev/null 2>&1; then break; fi
    sleep 0.5
    i=$((i + 1))
  done
  REL=""
  for p in $PW_PATHS; do REL="$REL ${p#web/}"; done
  # shellcheck disable=SC2086
  (cd web && npx playwright test $REL --workers=1) || RC=1
  kill "$BPID" 2>/dev/null
  wait "$BPID" 2>/dev/null
fi

exit "$RC"
