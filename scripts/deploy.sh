#!/usr/bin/env bash
# Idempotent deploy (task 13, R10.S1): build the UI, then `wrangler deploy`.
# Safe to run twice from a clean checkout - no manual UI steps. The container
# image (index included) is rebuilt by wrangler from deploy/Dockerfile.
# One-time setup first: docs/runbook.md (D1 database_id + secrets).
set -euo pipefail
cd "$(dirname "$0")/.."

(cd web && npm ci && npm run build)
npx --yes wrangler deploy --config deploy/wrangler.jsonc