# Build stop 3 — Checkpoint 3 (tasks 7, 8, 9)

Status: **CP3_COMPLETE** — locked CP3 gate GREEN + committed, no blockers, no Discovered Tasks.
Implementer: fresh strong child (qwen4-max). Date: 2026-12-15.

## Tasks done

- **Task 7 (risk:high) Guardian** — `backend/src/taxdome_qa/rag/guardian.py`:
  citation validation (canonicalized URL ∈ retrieved set: strip fragment +
  trailing slash, lowercase scheme+host, preserve path/query; hallucinated and
  external URLs stripped) + payments/permissions/tax marker guard over the
  question and cited article titles/URL paths (never full chunk text — the whole
  corpus is a tax product). Sensitive topic: ≥1 valid citation → Advisory
  "not certain - verify in the article" (streamed as a final token, budget
  reserved so the Answer stays ≤600 cl100k tokens); no valid citation →
  Abstention `sensitive_no_citation` (I4 cite-or-abstain). `canonical_url` /
  `extract_citations` moved from pipeline.py and re-exported there (existing
  callers/tests unchanged). Extraction regex now case-insensitive (a labelled
  uppercase-scheme variant caught the gap during TDD).
- **Task 8 (risk:high) Circuit breakers + guardrails** —
  `rag/breaker.py`: per-upstream `CircuitBreaker` (chat shared by primary AND
  fallback, embeddings, D1): CLOSED→OPEN on 5 consecutive counted failures OR
  >50% errors over ≥10 requests/30 s; counted = 5xx/timeout/connection, 429 and
  other 4xx EXCLUDED (429 → R5.S6 fallback retry); OPEN fails fast
  (`BreakerOpen`); lazy HALF_OPEN probe on the next request after
  `BREAKER_COOLDOWN_SECONDS` (default 30, test seam 1), one probe at a time,
  success→CLOSED, failure→OPEN; transitions logged to stdout
  (`breaker_transition` JSON) and spanned (pending spans flushed onto the turn's
  Trace row, best-effort). `GuardedChat`/`GuardedEmbedder`/`GuardedStore`
  adapters wrap the ports; consumer abandonment (token cap/disconnect) is not a
  health signal. `WorkersAIError`/`D1Error` carry `.status` for classification.
  Embeddings OPEN → SSE error (cosine gate cannot run); D1 OPEN/down →
  best-effort: route session prep degrades to a local context, answers still
  delivered, post-done writes stay best-effort. `rag/guardrails.py`:
  pattern/heuristic injection detector (override phrases, prompt-leak requests,
  persona hijack) → `abstention reason=injection_detected` BEFORE any LLM call,
  recorded in the Trace (outcome `injection_detected`); prompt isolation
  backstop (question is DATA, no tool exposure, system prompt now also forbids
  revealing/paraphrasing itself). `api/spend.py`: spend cap reads D1
  `SUM(query_events.cost)` MTD (INTEGER micro-USD, D024; `substr(created_at,1,7)`
  matches both D1 ISO and SQLite `datetime('now')` formats), bounded staleness
  ≤60 s per app instance, alert at 80% ($60) logged on fresh read, hard 100%
  ($75 = 75 000 000) → 503 `budget_exceeded`; read failure → last known value.
  Per-request ≤600 output tokens already enforced (CP2, unchanged).
  `EventStore.mtd_spend` added to ports + D1 adapter.
- **Task 9 (risk:normal) Load limits + availability wiring** —
  `api/limits.py`: global `TokenBucket` (2 rps, burst 20, injectable clock);
  chat route is now async: bucket check + `asyncio.Semaphore(20)` (held across
  the whole SSE stream, released in the stream wrapper's finally) → 429 +
  `Retry-After`; blocking store/spend prep offloaded via `run_in_threadpool`,
  sync pipeline iterated via `iterate_in_threadpool` (event loop stays
  responsive). Index preload at boot (`HybridSearcher.preload`, best-effort;
  lazy load remains if the index is absent). Keep-warm/pre-warm crons wired in
  `deploy/wrangler.jsonc` (`55 7 * * 1-5` pre-warm, `*/5 8-19 * * 1-5` +
  `0 20 * * 1-5` business-hours keep-warm; the scheduled /health handler lands
  with task 13). `scripts/load.js`: k6 ramp (≤2 rps hold, 25/s over-limit burst,
  p95≤10 s threshold) — written, NOT run (see deferred measurement).

Task checkboxes and the checkpoint box left UNMARKED (Coordinator only).

## TDD evidence (red@ → GREEN)

- `red@fb3c497f75e1524f3d2a18d14a646400dfb915a9` (verified
  `git merge-base --is-ancestor` of gates@8a23cdd): CP3 locked gate on the
  post-CP2 state → **11 failed, 2 passed**, EXIT=1 — pasted at line 1 of
  `reviews/gates-checkpoint-3.log`. (The 2 trivial passes: 429-exclusion and
  half-open recovery pass without a breaker; the other 11 fail on missing
  guardian/breaker/guardrail/limit behavior.)
- `gates@8a23cdd147f42b5a4451b44ce12e92fce69932c5`: CP3 locked gate →
  **13 passed**, EXIT=0.
- Per-task GREEN before commit: task 7 → locked guardian+pipeline 9/9 +
  differential 42/42; task 8 → locked guardian+breaker+guardrails 12/12 +
  CP1-2 serial 27/27 + unit 30/30; task 9 → locked limits 1/1 + CP3 13/13 +
  CP1-3 serial 40/40.

## Gate evidence (all in reviews/gates-checkpoint-3.log)

| entry | command | result |
|---|---|---|
| gates@8a23cdd | CP3 locked gate (4 files) | 13 passed, EXIT=0 |
| gates@8a23cdd | full serial `sh tests/run-locked.sh` | 40 passed (CP1-3) + 16 pytest/3 Playwright failed — ALL failures in CP4-5 files (eval/tracing/feedback/analytics/platform/chat UI), EXIT=1 (later checkpoints, not a regression; noted in the log) |
| gates@8a23cdd | serial scoped CP1-3 (9 files) | 40 passed, EXIT=0 |
| gates@8a23cdd | `bash scripts/gates.sh` | 11 gates + 12 negative smokes ok, EXIT=0 |
| gates@8a23cdd | `anti-slop .` | report-only DEGRADE signals, EXIT=0 |

Last gates@ entries (gates.sh, anti-slop) EXIT=0. No lockedFiles path touched
(`git diff --name-only fb3c497..HEAD` ∩ lockedFiles = ∅); test-lock.json
untouched (lockCommit 9db50fe).

Changed source exercised: locked CP3 tests drive the real app over HTTP
(guardian via chat SSE; breakers via scripted mock failures + real read-only
SQLite; guardrails via labelled probes + seeded query_events; limits via 25
concurrent posts) → exercise rag/guardian.py, rag/breaker.py, rag/guardrails.py,
api/spend.py, api/limits.py, the async chat route, store/d1.py mtd_spend,
llm/workers_ai.py status classification, main.py wiring. Unlocked differential
tests hit the modules directly (URL-variant/sensitive tables, injection/benign
tables, breaker state machine, bucket clock).

## A7 named limits recorded (docs/known-limits.md, new file)

- Task 7: (a) URL canonicalization = fragment/trailing-slash/scheme-host-case
  rules; exotic variants (http vs https, www, percent-encoding, path case) may
  slip — labelled slip cases in the differential test. (b) topic guard =
  keyword/category markers; novel phrasings may miss (labelled example).
- Task 8: injection detection = pattern/heuristic + prompt isolation backstop;
  novel injections may evade — differential vs human-labelled probe set, not
  the detector's output. Spend-read degradation (last known value on D1
  outage) documented. query_events analytics WRITING is task 11 (CP5): CP3
  implements the read/MTD/staleness/alert/hard-503 logic; locked tests seed
  rows in local SQLite — sequencing, not a CP3 gap.
- Task 9: local rate logic locks at CP3; deployed measurement deferred (below).

## Deferred task-9 measurement (explicit)

The DEPLOYED-service NFR measurement — k6 ramp against the deployed warm URL,
cold-start ≤60 s via CF dashboard/wrangler tail sleep→ready timestamps,
retrieval/ttft/total p95 (R6.S2, R5.S5) — is DEFERRED to Checkpoint 13-14
(tasks 13-14). No deploy exists at CP3 and none was attempted; k6 is not
installed in this environment. `scripts/load.js` is committed as the runnable
check; cron wiring is committed; the scheduled handler lands with task 13.
Recorded in docs/known-limits.md and here.

## Files changed (fb3c497..7dfcfdf)

- New: `backend/src/taxdome_qa/rag/{guardian,breaker,guardrails}.py`,
  `backend/src/taxdome_qa/api/{spend,limits}.py`,
  `backend/tests/test_{guardian,breaker,guardrails,limits}.py`,
  `scripts/load.js`, `docs/known-limits.md`,
  `changes/build-support-qa-mvp/reviews/gates-checkpoint-3.log`.
- Modified: `rag/pipeline.py` (guard wiring, injection refusal, breaker spans,
  prompt leak-resistance), `api/__init__.py` (async chat, limits, spend 503,
  degraded prep, ChatResponse advisory/trace_id/cost, 429/503 responses),
  `main.py` (breaker/guard/spend/bucket/semaphore wiring, preload),
  `store/d1.py` (mtd_spend, D1Error.status), `llm/workers_ai.py`
  (WorkersAIError.status), `ports.py` (EventStore.mtd_spend),
  `retrieval/hybrid.py` (preload), `deploy/wrangler.jsonc` (crons),
  `contracts/openapi.json` + `web/src/api/generated/schema.ts` (re-dump +
  codegen, drift gate ok), `gitleaks.toml` (CP3 gate-log allowlist).
- Commits: d3446dc (task 7) → e08be21 (task 8) → d18b876 (task 9 + contracts) →
  8a23cdd (known-limits) → 7dfcfdf (gate log + allowlist).

## Caveats

1. anti-slop report-only DEGRADE signals (EXIT=0): ports.py
   `function_clone_cluster` (Protocol stubs by design, CP2 carryover);
   pipeline.py `global_statement`/`empty_except`/noqa BLE001 (tokenizer
   singleton + best-effort resilience boundaries, CP2 carryover + new
   `_flush_breaker_spans`); breaker.py `exact_duplicate_pair` (the two guarded
   adapters' identical 2-line constructors — deliberate, not worth an
   abstraction); spend.py/main.py/api `empty_except`/`lint_escape` (documented
   degradation boundaries: last-known spend, best-effort preload, D1-down
   prep); workers_ai.py `god_function` stream (CP2 carryover);
   test_guardrails.py `pass_placeholder` (FakeEvents.add_event test double).
2. Contract debt (CP2, still open, NOT CP3 scope): SSE error payload key
   `{message}` vs proposal `{code}` — reconcile at task 11 contract re-dump
   before task 12 UI consumes it (docs/known-debt.md row "contract mvp-cp2").
   CP3 added 429/503 responses + ChatResponse fields; error event key unchanged.
3. gitleaks: CP3 gate log pastes test JWTs signed with the COMMITTED public test
   secret (harness.py) — allowlisted by path, same pattern as CP1/CP2
   (known-debt S1 tracks removing the pattern at the security/deploy task).
4. Live smoke (env Workers-AI-only token, account 24c0…c42a): bge-m3 embed ok
   (1024d); gemma-4-26b chat streams "OK." at max_tokens=600. At max_tokens=20
   the answer is empty — the CP2-known reasoning-budget behavior (reasoning
   consumes the budget before content), not a regression. No deploy attempted
   (token is Workers-AI-scoped by design); wrangler config never read (policy).
5. Breaker cooldown env seam: `BREAKER_COOLDOWN_SECONDS` read at app creation
   (default 30; locked suite sets 1). Production default 30 s per D020.
6. `docs/known-limits.md` created at CP3 with tasks 7-9 entries; task 14
   consolidates the full document (earlier tasks' A7 notes remain on their
   tasks.md lines until then).

## Discovered Tasks

None.

children closed: n/a (no subagents spawned)
