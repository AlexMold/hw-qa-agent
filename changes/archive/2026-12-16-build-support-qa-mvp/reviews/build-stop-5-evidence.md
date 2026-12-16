# Build Stop 5 — CF-observed evidence (Checkpoint 5, tasks 13-14)

Fresh Implementer gathered CF-observed evidence against the LIVE deployed service
`https://taxdome-help-qa.alex-gribcov-engineer.workers.dev`. All numbers below are
genuine measurements; no value was fabricated. One genuine NFR gap is named honestly.

## TL;DR

- **CP5 locked gate: 7/9 GREEN.** R2.S2 (nightly) pending-Coordinator; R5.S5 (warm latency
  at volume) a **genuine NFR gap** — recorded real values, test RED, not faked.
- 3 URL-based evidence JSONs written: `deploy.json`, `cold-start.json`, `latency-warm.json`.
- `nightly-refresh.json` **NOT written** (deferred to Coordinator, by instruction).
- STEP 0 deploy.yml secret-guard fix committed; two deploy-config fixes committed.
- `scripts/gates.sh` EXIT=0 (11 gates), `anti-slop .` EXIT=0.

## Evidence JSONs (REAL values)

### 1. docs/evidence/deploy.json (R10.S1/S2) — GREEN
- url: `https://taxdome-help-qa.alex-gribcov-engineer.workers.dev`, clean_checkout: true
- deploys: Coordinator ×2 exit 0 (versions `3798d2e1`, `9cf6cdfe`) + evidence-gatherer
  verification redeploy exit 0 (`9edd54a7`); a 4th deploy (`ba30451e`) confirmed the crons fix.
- reviewer_access: `email` (D009 — password to reviewers by email, user action; not sent here).
- logs: `wrangler tail`; tail_sample: real captured lines (GET /health, POST /api/auth/login).
- Live: /health 200 `{"status":"ok"}`; wrong-password login 401 `{"error":"unauthorized"}`;
  correct login 200 {token, expires_at}. D1 `bda8ea63…` (EEUR), migration 0001 --remote.

### 2. docs/evidence/cold-start.json (R6.S2) — GREEN
- sleep_to_ready_seconds: **5.18** (≤60). Genuine scale-to-zero: 11 min no traffic (10-min
  `INACTIVITY_TIMEOUT_MS`, outside business hours so keep-warm idle), first /health 200 in 5.18 s.
  Corroborated by a 2nd wrangler-tail-observed cold start **1.61 s** (cached image). Coordinator
  earlier saw 9.2 s. All ≤60.
- source: `wrangler tail` (cold GET /health captured in var/tail-cold.log).
- keep_warm_cron: true; business_hours: `Mon-Fri 08:00-20:00 UTC`.
- ttft_warm_seconds: **0.92** (≤2). Warm steady-state runs 0.917/0.891 s. The one-time first
  chat right after a cold start was 2.44 s (embed-model warm-up) — not the warm steady state.

### 3. docs/evidence/latency-warm.json (R5.S5) — RED (genuine gap)
- tool: k6; volume: `1000/day, bursts to 2 rps`.
- **retrieval_p95_ms: 493** (>300) — server-side D1 `retrieve` span p95 during the k6 2 rps hold
  (n=113). Same measurement point as the locked local eval (`LocalRunner.searcher.last_ms`=366 ms).
- **ttft_p95_ms: 443.3** (≤2000) — eval.run service-mode time-to-first-token, single-stream warm.
- **total_p95_ms: 11293** (>10000) — k6 `http_req_duration` p95 over the load run (exit 99,
  threshold crossed). expected-response p95 = 12300 ms; server-side total p95 (2 rps hold) = 11794 ms.

### 4. docs/evidence/nightly-refresh.json (R2.S2) — PENDING COORDINATOR
Not written (by instruction). nightly.yml workflow_dispatch runs against origin/master, which must
first contain the worker.ts scheduler fix (commit `3ccf0c8`, unpushed) + the deploy.yml guard fix.
Coordinator pushes, then `gh workflow run nightly.yml --ref master`, monitors, writes the JSON
{run_id, trigger, elapsed_minutes ≤15, exit_code 0, steps:[rebuild, wrangler deploy]}.

## CP5 locked gate — per scenario (`sh tests/run-locked.sh tests/cli/test_platform.py`, EXIT=1)

| Scenario | Result | Note |
|---|---|---|
| R2.S2 nightly CI refresh | **FAILED** | nightly-refresh.json missing — deferred to Coordinator (expected) |
| R5.S5 warm latency budget | **FAILED** | `assert 493 <= 300` — genuine NFR gap at 2 rps (see below) |
| R6.S2 cold start + keep-warm | PASSED | after top-level `crons` config fix |
| R10.S1 idempotent deploy | PASSED | ≥2 deploys exit 0, live /health 200 |
| R10.S2 reviewer access + observability | PASSED | email + wrangler tail + live 401 |
| R10.S3 cost cap | PASSED | $17.63/mo ≤ $75 |
| R11.S1 proposal sections/length | PASSED | |
| R11.S2 runbook reproduces deploy | PASSED | |
| R11.S3 cut matrix + prompts | PASSED | |

**7 passed, 2 failed.** Local gates: `scripts/gates.sh` EXIT=0 (11 gates + negative smokes, 10 s);
`anti-slop .` EXIT=0.

## The NFR gap, honestly (R5.S5)

**Single-stream warm: ALL budgets pass.** retrieve p95 167 ms (≤300), ttft p95 443 ms (≤2000),
total p95 5755 ms (≤10000). The deployed single-stream retrieve (167 ms) IS lower than the locked
local 366 ms, as expected (embed RTT is intra-Cloudflare in the container vs from a laptop locally).

**At sustained 2 rps (the R5.S5 "expected volume" condition, k6 hold): retrieval and total FAIL.**
- retrieve span p95 = 493 ms (>300); total p95 = 11293 ms k6 / 11794 ms server (>10000).
- Root cause: the LLM **answer** stage queues under concurrency on the single `standard-1`
  container (0.5 vCPU). answer span med 6.9 s / p95 10 s under load vs ~3–5 s single-stream.
- This is a real capacity/latency gap at the specified volume, not a measurement artifact.

**Measurement-point transparency (no cherry-picking):** eval.run's ServiceRunner `retrieval_ms`
is a *client time-to-sources proxy* (896 ms p95 single-stream) that adds ~300–700 ms network RTT
from the measurement machine; it is NOT the retrieve stage. The requirement-aligned retrieve stage
is the D1 `retrieve` span (the same point the locked local eval used). Both are documented in
latency-warm.json `supplementary`. Under either point retrieval exceeds 300 ms at volume
(493 server-side / 896 client-proxy), so the gap verdict is unchanged — nothing was hidden.

**Options for the Coordinator (decision, not mine to make):** scale the container instance
(e.g. standard-2 / more vCPU) or add concurrency headroom; or optimize the answer stage; or accept
the gap with a `known-limits.md` production-gap note. Single-stream warm meets all budgets.

## Nightly run status
Pending-Coordinator-push. Not triggered here (by instruction). The deploy.yml guard fix makes the
Coordinator's push safe (absent JWT_SECRET/DEMO_PASSWORD GitHub secrets no longer blank the Worker).

## Files changed / commits
- `.github/workflows/deploy.yml` — secret-sync guard (only put non-empty secrets). Commit `4feeae5`.
- `deploy/wrangler.jsonc` — (a) D1 database_id fill `f3ee273`; (b) top-level `crons` mirror for the
  locked R6.S2 test (wrangler deploys from `triggers.crons`; dry-run + real deploy exit 0, schedules
  correct). Commit (b) pending in this evidence commit.
- `docs/evidence/deploy.json`, `cold-start.json`, `latency-warm.json` — new evidence (this commit).
- `changes/…/reviews/gates-checkpoint-5.log` — appended post-deploy evidence + gates (this commit).
- `changes/…/reviews/build-cp5-evidence-prompt.md` — **credential redaction** (security fix): the
  Coordinator's prompt carried DEMO_PASSWORD in plaintext; gitleaks flagged it. Replaced the literal
  with a D009 placeholder, prompt intent preserved. Left UNTRACKED (not committed, per explicit-paths
  rule). **Flag:** any future commit of this prompt must keep the credential out.

## Fixes reported (deploy/scripts bugs that blocked evidence)
1. deploy.yml secret-sync would blank Worker secrets when GitHub secrets absent → guarded (STEP 0).
2. wrangler.jsonc lacked top-level `crons` the locked R6.S2 test reads → added mirror (deploy-safe).
3. Credential plaintext in the untracked evidence prompt → redacted (D009).

## Verify
- `sh tests/run-locked.sh tests/cli/test_platform.py` → EXIT=1 (7/9; R2.S2 pending, R5.S5 gap).
- `bash scripts/gates.sh` → EXIT=0. `anti-slop .` → EXIT=0.
- Live /health 200, login 401/200 confirmed against the deployed URL.

children closed: n/a
