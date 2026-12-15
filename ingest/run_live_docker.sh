#!/bin/sh
# Bounded live-crawl evidence run in Docker (R1.S2 / R1.S3).
#
#   sh ingest/run_live_docker.sh                 # headed (xvfb) live crawl, sample 16
#   INGEST_HEADLESS=1 sh ingest/run_live_docker.sh --real-challenge   # challenge evidence
#
# xvfb-run must never be container PID 1 (it starts Xvfb but never execs python):
# --init puts tini at PID 1 and sh -c + timeout bound the whole attempt. On timeout
# the container exits non-zero; kill it (docker kill <id>) and record the failure.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p docs/evidence var
docker build -q -t taxdome-ingest -f ingest/Dockerfile . >/dev/null
exec docker run --rm --init \
  -e INGEST_HEADLESS="${INGEST_HEADLESS:-0}" \
  -v "$ROOT/docs/evidence:/app/docs/evidence" \
  -v "$ROOT/var:/app/var" \
  taxdome-ingest \
  sh -c "timeout ${CRAWL_TIMEOUT:-300} xvfb-run -a python -m ingest.record_evidence --sample ${SAMPLE:-16} $*"