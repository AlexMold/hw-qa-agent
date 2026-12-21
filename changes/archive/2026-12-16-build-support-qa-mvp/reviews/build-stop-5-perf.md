# Build stop 5 (perf) — R5.S5 completion attempt on standard-4 (account-max instance)

Status: **R5.S5 GENUINE NFR GAP — all three latency budgets still missed on the
largest possible container instance. Real values recorded, NOT faked. Escalated
to the Coordinator/user.** The binding constraint is upstream Workers AI, not
container CPU or cost. 8/9 CP5 locked scenarios pass; gates.sh EXIT=0.

## What I did (continue from the prior worker's standard-3 deploy)

1. Verified the prior worker's standard-3 was live (Containers API: vcpu=2,
   memory=8192, disk=16000, running since 07:54:48; `container_start standard-3`
   in its tail). Re-deployed the current worker.ts (idempotent, env token only
   per policy) → version 96200ed4, DEPLOY_EXIT=0.
2. Measured standard-3 at the R5.S5 condition (k6 ramp ≤2 rps / 20-stream hold):
   **retrieval p95 460 ms, total p95 24110 ms** — worse total than standard-1
   (11293). Single-stream warm ttft p95 4964 ms (upstream first-token spikes).
3. Ran the decisive bottleneck probe (`var/ai-concurrency-probe.py`, gemma-4-26b
   streaming DIRECT with no container): concurrency 1 total p95 24.3 s →
   concurrency 15 total p95 38.2 s. Upstream stretches under concurrency with no
   container involved → a bigger container cannot fix total_p95.
4. Tried the next AND largest size, **standard-4 (4 vCPU / 12 GiB / 20 GB)** —
   the account maximum (Cloudflare limits: vCPU/instance=4, memory=12 GiB,
   disk=20 GB; custom instances cannot exceed it). Deployed (version 6ec7442b,
   DEPLOY_EXIT=0); the size-change logic destroyed standard-3 (exit 137) and
   started standard-4. Confirmed via `wrangler tail` (`container_start
   standard-4`) AND the Containers REST API (`configuration {vcpu:4,
   memory:12288, disk:20000}`, state running).
5. Re-measured standard-4 (warm login + chats, k6, eval.run, D1 spans, cost).

## REAL measured values — standard-4 (the final deployed instance)

| budget | target | measured | point | verdict |
|---|---|---|---|---|
| retrieval_p95 | ≤300 ms | **352 ms** | server-side D1 `retrieve` span p95 during the 2 rps hold (n=121) | FAIL |
| ttft_p95 | ≤2000 ms | **2813.1 ms** | eval.run service-mode, single-stream warm (`--limit 20 --concurrency 1`) | FAIL |
| total_p95 | ≤10000 ms | **10105.3 ms** | k6 `http_req_duration` p95 at 2 rps (expected-response p95 11304.4) | FAIL (marginal, ~1% over) |

- k6 window 08:23:05Z→08:25:11Z, exit 99 (threshold crossed), 340 reqs, checks
  99.72%, http_req_failed 44.1% (mostly the 25 rps over-limit burst → 429 +
  Retry-After; 1 chat timeout at 30 s).
- 2 rps hold server-side: retrieve med 196 / p95 352 / max 426; answer med 6570
  / p95 9733; server_total p95 10746.
- Single-stream warm: ttft 18/20 turns ≤868.8 ms, but two upstream first-token
  spikes (g018 = 23946.9 ms, g001 = 2813.1 ms) drive p95 to 2813.1. Server-side
  retrieve spans 150–487 ms (p95 467) — the bge-m3 embedding call inside
  `retrieve` is spiky and exceeds 300 even single-stream this window.

## Why no instance size meets the budgets (root cause)

- **Upstream Workers AI is the binding constraint, not container CPU.** The
  direct no-container probe stretches gemma-4-26b total p95 24.3 s→38.2 s from
  concurrency 1→15. The deployed answer stage queues on the same upstream
  capacity (answer p95 9733 ms at 2 rps).
- **Container CPU sensitivity is real but exhausted at the account max.**
  standard-3 (2 vCPU) total p95 24110 → standard-4 (4 vCPU) 10105 (halved), and
  retrieve 460→352. standard-4 is the largest instance Cloudflare allows
  (vCPU/instance=4); there is no bigger size, named or custom.
- **The retrieve budget is upstream-bound too.** `retrieve` = bge-m3 embedding
  network call + FTS5 + cosine. Single-stream retrieve p95 is already 467 this
  window (vs 167 at 06:00 on standard-1) — upstream embedding latency is
  degraded ~2–3× right now. No container size removes that network tail.
- **uvicorn is single-worker** (GIL-bound asyncio token relay). Adding workers
  would break the per-process global 2 rps / 20-in-flight rate limiter (locked
  R6.S1/R5.S5) — not an available fix.
- **No allowed config lever passes without weakening a locked test/decision.**
  The chat model is pinned by D015/D019 (quality gates calibrated on
  gemma-4-26b); switching it to pass perf would invalidate locked quality
  evidence. Editable files (worker.ts/wrangler.jsonc/cost/docs/evidence) offer
  no legitimate latency lever beyond instance size, which is maxed.

## Cost ≤ $75 check (R10.S3) — PASS

`python scripts/cost_estimate.py` (standard-4: 4 vCPU / 12 GiB / 20 GB, 300 awake
h, 1000 queries/day): **total_monthly_usd 40.89**, breakdown workers_paid 5.00 +
container 34.39 + workers_ai 1.50 + d1 0.00, volume "1000 queries/day",
COST_EXIT=0 (≤ $75 D008 cap). **Cost is NOT the binding constraint** — the
maximum affordable instance still misses the latency budgets.

## CP5 locked gate per scenario (`sh tests/run-locked.sh tests/cli/test_platform.py`)

| scenario | verdict | note |
|---|---|---|
| R2.S2 nightly CI refresh | PASS | nightly-refresh.json present (run 49739212958) |
| **R5.S5 warm latency budget** | **FAIL** | assert 352 ≤ 300 — genuine NFR gap on the account-max instance (retrieval 352>300, ttft 2813>2000, total 10105>10000) |
| R6.S2 cold start + keep-warm | PASS | |
| R10.S1 idempotent deploy | PASS | 2+ deploys EXIT=0 |
| R10.S2 reviewer access + observability | PASS | |
| R10.S3 cost cap | PASS | $40.89 ≤ $75 |
| R11.S1 proposal sections + length | PASS | |
| R11.S2 runbook reproduces deploy | PASS | |
| R11.S3 cut matrix + prompts | PASS | |

**1 failed, 8 passed** (EXIT=1). `bash scripts/gates.sh` → **GATES_EXIT=0** (11
gates + negative smokes in 13 s). Gate log appended under
`gates@3715989c93d081cfb5f8d5ca0b7d08468fedefad:` at line start.

## Remaining gap (honest) and what would actually close it

R5.S5 cannot be met by container sizing on this architecture. The residual is
upstream Workers AI inference latency (gemma-4-26b generation queueing under
concurrency + spiky bge-m3 embeddings). Real production fixes (out of scope for
this perf task, need user/Coordinator decisions):
- a faster/dedicated inference path — provisioned throughput, a smaller/faster
  chat model (requires re-running the R9 quality gate + a decision-log entry,
  since D015/D019 pin the model), or streaming-friendly serving;
- query-embedding caching to cut the `retrieve` network tail (an app change
  outside the editable-file list, needs its own tests/decision);
- re-measuring when upstream Workers AI is healthier (latency this window is
  degraded ~2–3× vs the 06:00 baseline; the marginal total_p95 10105 may dip
  under 10000 under better upstream conditions, but retrieve/ttft are
  upstream-bound and were honestly recorded as failing now).

**Decision left deployed: standard-4** (best available latency: total 10.1 s vs
standard-3's 24.1 s, retrieve 352 vs 460; within the $75 cap). It is the account
maximum and the honest best-effort state. The Coordinator escalates the R5.S5
gap to the user.

## Files changed (committed 3715989, explicit paths)

- `deploy/worker.ts` — INSTANCE standard-3 → standard-4 (account-max).
- `scripts/cost_estimate.py` — standard-4 specs (4 vCPU / 12 GiB / 20 GB), $40.89/mo.
- `docs/evidence/latency-warm.json` — REAL standard-4 values (retrieval 352,
  ttft 2813.1, total 10105.3), honest measurement_note/gaps, supplementary
  single-stream + 2 rps hold + k6 + instance comparison + upstream probe + cost.
- `docs/known-limits.md` — instance bullet standard-1 → standard-4; added an
  honest "Latency at volume (R5.S5, unmet)" production-gap bullet.
- `docs/service.md` — NOT changed (it names no instance size or specific cost;
  only the generic ≤$75 cap, which still holds).
- Review artifacts (this commit): `reviews/gates-checkpoint-5.log` (appended),
  `reviews/build-stop-5-perf.md` (this report), `reviews/build-cp5-perf2-prompt.md`
  (task prompt retained).

Locked files / test-lock.json untouched. `.context/` clean (git status grep
empty). var/demo-password.txt not committed (git-ignored). No task checkboxes
marked. Not pushed (Coordinator pushes).

children closed: n/a