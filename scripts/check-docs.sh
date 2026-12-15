#!/usr/bin/env bash
# Docs gate (task 14, R11): required deliverables exist and carry the required
# content. Mirrors the locked assertions in tests/cli/test_platform.py.
set -euo pipefail
cd "$(dirname "$0")/.."

for f in proposal.md docs/service.md docs/runbook.md docs/known-limits.md docs/agent-prompts.md; do
  if [ ! -s "$f" ]; then
    echo "missing or empty: $f" >&2
    exit 1
  fi
done

# Runbook reproduces rebuild -> eval -> redeploy (R11.S2).
grep -q 'ingest --source=snapshot' docs/runbook.md
grep -q 'eval.run' docs/runbook.md
grep -q 'wrangler deploy' docs/runbook.md

# Known limits carry production-gap notes (R11.S3).
grep -qi 'production' docs/known-limits.md

# Proposal topics + length cap (R11.S1).
low=$(tr '[:upper:]' '[:lower:]' < proposal.md)
for topic in audience problem nfr rollout handoff risk assumption "open question"; do
  case "$low" in
    *"$topic"*) ;;
    *) echo "proposal missing topic: $topic" >&2; exit 1 ;;
  esac
done
case "$low" in
  *fr*|*"functional requirement"*) ;;
  *) echo "proposal missing FR topic" >&2; exit 1 ;;
esac
words=$(wc -w < proposal.md | tr -d ' ')
if [ "$words" -gt 1500 ]; then
  echo "proposal too long: $words words (>1500)" >&2
  exit 1
fi

echo "docs ok (proposal $words words)"