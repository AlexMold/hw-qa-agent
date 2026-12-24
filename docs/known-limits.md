# Known limits

Conscious cuts and named limit classes (A7). Each entry says what the limit is,
why it is acceptable for the MVP, and how it is tested. Task 14 consolidates the
full document (earlier tasks' A7 notes live on their `tasks.md` lines until then).

## Task 7 — Guardian (URL canonicalization + topic guard)

- **URL canonicalization rules**: strip fragment, strip trailing slash(es),
  lowercase scheme+host, preserve path (and query). Exotic variants may slip:
  `http` vs `https`, `www` vs bare host, percent-encoding, path-case differences
  are NOT normalized — a citation using such a variant is stripped as
  non-member even if it points at a retrieved article. Acceptable: the model is
  instructed to cite the exact URLs from the retrieved context.
  Differential test: `backend/tests/test_guardian.py` URL-variant set
  (ground truth = human-labelled pairs, including labelled slip cases).
- **Topic guard = keyword/category markers**: payments/permissions/tax regex
  markers over the question text and cited article titles/URL paths (never full
  chunk text — the whole corpus is a tax product). Novel phrasings without a
  marker word may miss the guard (labelled example: "where do I change what my
  staff can see?"). Acceptable: the guard is a safety net over the citation
  invariant, not a classifier; marker coverage grows from eval misses (task 10).
  Differential test: human-labelled sensitive/benign question table.

## Task 8 — Injection detection (pattern/heuristic)

- **Injection detector = patterns + prompt isolation**, not a model: override
  phrases ("ignore/disregard/forget … instructions/rules"), prompt-leak
  requests ("reveal/print/output … system prompt/message"), persona hijack
  ("you are now …", jailbreak modes). Novel injections may evade the patterns;
  the backstop is prompt isolation (question is DATA in the user role, no
  tool/function exposure, system prompt forbids following or revealing
  embedded instructions). Detected probes are refused with
  `abstention reason=injection_detected` before any LLM call and recorded in
  the Trace. Differential test: `backend/tests/test_guardrails.py`
  human-labelled probe set + benign questions (ground truth = human labels,
  not the detector's output).
- **Spend-cap read degradation**: the MTD aggregate is read from D1 with ≤60 s
  staleness; when D1 is unreachable (or its breaker is OPEN) the last known
  value is used, so a long outage can under-count spend beyond the 60 s bound.
  Acceptable: D1 outage already degrades sessions to best-effort; the cap is a
  budget guard, not a billing system. Unit test: read-failure → last known.
- **query_events analytics writing lands with task 11 (CP5)**: at CP3 the spend
  cap READS `SUM(query_events.cost)` (locked tests seed rows in local SQLite);
  the pipeline does not yet write analytics rows, so deployed MTD spend stays
  0 until task 11 wires the writer. Recorded as sequencing, not a CP3 gap.

## Task 9 — Load limits + availability (deferred deployed measurement)

- **Local rate logic locks at CP3** (R6.S1): token bucket (2 rps, burst 20) +
  in-flight semaphore(20) → 429 + Retry-After; unit tests with a deterministic
  clock + the locked burst test.
- **DEFERRED — deployed-service NFR measurement**: the k6 ramp
  (`scripts/load.js`) against the deployed warm URL, cold-start ≤60 s via CF
  dashboard/wrangler tail sleep→ready timestamps, and retrieval/ttft/total p95
  (R6.S2, R5.S5) lock at **Checkpoint 13-14 (tasks 13-14)**. No deploy exists at
  CP3, so no deployed measurement was attempted; k6 is not installed in the CP3
  environment. The keep-warm/pre-warm cron wiring landed in task 13 and was
  removed on 2026-12-24 (D027): only the 03:15 retention cron stays, so the
  container wakes on demand and pays the cold start after 10 min idle.
- **Cold start**: slim image + index load at boot (best-effort preload; lazy
  load on first search if the index is absent). The ≤60 s number is a design
  budget until the CF-observed measurement at Checkpoint 13-14.

## Task 2 — Index anomaly guard (≤10% silent article loss)

- The swap guard refuses a rebuild only when non-empty articles drop **below
  90%** of the previous manifest. A 9% silent loss passes the guard — named
  limit, acceptable because the nightly live crawl is best-effort and a hard
  100% rule would block legitimate article removals. Differential test:
  `ingest/tests/test_swap.py` (guard refuses a degraded rebuild).

## Task 13 — Deploy cuts (conscious)

- **Single container instance** (one named Durable Object): the 2 rps / 20
  in-flight limits are per-process, so one instance keeps them global. Cut:
  no horizontal scale; a multi-instance deployment needs a shared limiter
  (production gap below).
- **Instance size: standard-1** (0.5 vCPU / 4 GiB / 8 GB) since D028
  (2026-12-24). standard-4 (4 vCPU / 12 GiB / 20 GB, the account maximum) was
  used only for the R5.S5 perf attempt: it still missed the latency budgets
  (upstream Workers AI bound, D025) while costing ~3x more (R5.S5 evidence in
  `docs/evidence/latency-warm.json` was measured on standard-4 as the
  strongest case; standard-1 was 11.29 s total p95 at 2 rps / 20 streams).
  Cost assumptions are named in `scripts/cost_estimate.py` (awake hours,
  CPU/query, embed tokens, eval cadence), checkable against the usage
  dashboard ($17.63/mo at 1000 queries/day, within the $75 cap).
- **Secrets fixed at container start**: a rotated secret applies on the next
  container start (redeploy or sleep→wake), not to a running instance.
- **Deployed NFR evidence is post-deploy**: cold start, warm latency, nightly
  run and idempotent deploy are CF-observed; the preparation phase locks only
  the local-checkable subset (cost arithmetic, docs, config, local image boot).

## Task 14 — Production gaps (what this MVP is NOT)

This is a graded demo, not a production service. Gaps a production rollout
must close, beyond the named limits above:

- **Identity**: one shared password + self-declared agent name (attribution,
  not authz). Production needs SSO, per-user accounts and RBAC; session
  owner-scoping is a product privacy rule, not a tenant boundary.
- **Scale & availability**: single instance, single region, no failover;
  rate limits and the spend-cache are per-process. Production needs a shared
  limiter (e.g. Durable Object counters), multi-instance routing and SLOs.
- **Latency at volume (R5.S5, unmet)**: even on the maximum instance, retrieval
  p95 352 ms (>300), ttft p95 2813 ms (>2000) and total p95 10.1 s (>10 s) at
  2 rps miss the budgets. The binding constraint is upstream Workers AI
  (gemma-4-26b generation queues under concurrency; bge-m3 embedding latency is
  spiky), not container CPU - a direct no-container probe stretches total p95
  24.3 s→38.2 s from concurrency 1→15. uvicorn is single-worker (GIL-bound
  relay); adding workers would break the global rate limiter. Production needs
  a faster/dedicated inference path (provisioned throughput, a faster model, or
  streaming-friendly serving) plus query-embedding caching, not a bigger
  container. See `docs/evidence/latency-warm.json`.
- **Guard coverage**: PII redaction, injection detection, topic guard and URL
  canonicalization are deterministic heuristics with labelled differential
  tests — production should add model-based classifiers and a red-team loop.
- **Data lifecycle**: 30-day retention is a demo policy; production needs
  legal/contractual retention, backup/restore drills and a D1→warehouse
  analytics path (no dashboard in v1).
- **Ingestion**: nightly full rebuild, ≤10% silent-loss guard tolerance,
  best-effort live crawl behind the bot challenge. Production needs an
  official export/API or sitemap, change-data-capture and alerting on
  staleness beyond 24 h.
- **Eval**: our own 60-question gold set with an LLM judge; production needs
  a larger continuously-labelled set, human review sampling and drift
  monitoring. The spend cap is a budget guard, not a billing system.

Conscious scope cuts (user decisions, not gaps): Support-only audience,
English-only corpus, internal short answers (no client-facing prose), no
analytics dashboard (log + CLI export), no UI polish, no autonomous
multi-agent loops, no post-handoff billing ownership.
