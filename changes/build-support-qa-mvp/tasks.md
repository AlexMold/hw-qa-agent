# Tasks — build-support-qa-mvp

Change type: **API/UI**   # adds HTTP API + data contracts + rendered chat UI. Runs /tests (locked behavioral suite) before /build. Prior change scaffold-support-qa delivers the bootable stub (routes enumerated) so RED fails on assertion, not on boot.

## Tasks

### 1. Corpus ingestion + index build — risk: high, size: M
- [x] Copy the corpus snapshot (691 markdown pages) from the snapshot directory and the Playwright crawl script from `ingest_playwright.mjs` into the repo (`corpus/`, `ingest/`), rewrite as Python: `--source=live` (Playwright in Docker, help.taxdome.com only, locale en, exclude client-help subdomain) and `--source=snapshot` (committed corpus + embeddings cache); clean HTML→markdown, chunk on h1–h3 (~1800/~350 overlap) with metadata, embed via Workers AI bge-m3 (1024d), build FTS5 + vectors.npy + committed manifest.json (sha256 per chunk, page count).
Acceptance: R1.S1, R1.S2, R1.S3 pass · Verify: `python -m ingest --source=snapshot && pytest ingest/tests -q` · Depends: none · Files: ingest/__main__.py, ingest/crawl.py, ingest/chunk.py, ingest/index.py, ingest/tests/test_ingest.py, corpus/ · Req: R1
- A7 named limit class: HTML extraction limited to article/main DOM with noise selectors; navigation-unreachable articles, non-English subdomains, /core-setup-guide steps 2–5 excluded (named limit → docs/known-limits.md). Differential test: snapshot rebuild chunk count + per-chunk sha256 match the committed manifest (ground truth = committed corpus).
- TDD (risk: high): expected RED — ingest module absent, snapshot test fails on ImportError.

### 2. Index anomaly guard + nightly CI refresh — risk: normal, size: S
- [x] Blue/green index swap with anomaly guard (refuse if non-empty articles < 90% of previous manifest); CI cron `0 3 * * *` rebuild + `wrangler deploy` (≤15 min, staleness ≤24 h), live-mode fallback to snapshot + alert on challenge.
Acceptance: R2.S1, R2.S2 pass · Verify: `pytest ingest/tests/test_swap.py -q && grep -q '0 3 \* \* \*' .github/workflows/nightly.yml` · Depends: 1 · Files: ingest/swap.py, .github/workflows/nightly.yml, ingest/tests/test_swap.py · Req: R2
- A7 named limit: the guard accepts up to 10% silent article loss (a 9% drop passes); recorded in docs/known-limits.md. R2.S2 (CF-observed nightly) locks at Checkpoint 13-14; evidence = a `workflow_dispatch` run + the schedule grep if no 03:00 window occurs before the deadline. Local anomaly logic locks at Checkpoint 1-3.

### 3. JWT auth (zenith pattern) — risk: high, size: M
- [x] POST /api/auth/login {password, agent_name} → HS256 JWT (PyJWT, pinned iss/aud, exp+iat ≤24 h, agentId claim, generic 401, secret ≥32 fail-fast, login rate-limit 5/min/IP → 429), auth middleware on all product routes, dev-minter CLI refusing production.
Acceptance: R3.S1, R3.S2, R3.S3 pass · Verify: `pytest backend/tests/test_auth.py -q` · Depends: none · Files: backend/src/taxdome_qa/api/auth.py, backend/src/taxdome_qa/api/minter.py, backend/tests/test_auth.py · Req: R3
- TDD (risk: high): expected RED — login is the scaffold 501 stub; test expects 200+valid JWT, 401 on bad password/expired/tampered/alg-confusion, 429 on login flood. Invariant guard: agentId only from verified claims.

### 4. PII sanitizer — risk: high, size: S
- [x] Deterministic PII sanitizer (regex email/phone/card/account-tax-id + name dictionary) → SanitizedQuestion with tokens (`[CLIENT_NAME]`, `[ACCOUNT_ID]`, …); applied BEFORE any LLM call, before logging and before the retrieval query is built; stdout log filter excludes raw question text; feedback comments sanitized. Ships before its consumers (tasks 5, 6).
Acceptance: R5.S4 pass · Verify: `pytest backend/tests/test_sanitize.py -q` · Depends: none · Files: backend/src/taxdome_qa/rag/sanitize.py, backend/tests/test_sanitize.py · Req: R5
- A7 named limit class: redaction = regex + dictionary, NOT full NER; novel name forms may pass (named limit → docs/known-limits.md). Differential test vs a labelled PII corpus (ground truth = human-labelled strings).
- TDD (risk: high): expected RED — sanitizer absent; test expects a name/email redacted before egress and no raw substring in stdout.

### 5. Sessions + D1 store adapter — risk: normal, size: M
- [x] D1 REST store adapter (SessionStore/TraceStore/FeedbackStore/EventStore ports) against local `wrangler d1 --local`/miniflare for tests; sessions/turns CRUD, agent-scoped read (cross-agent → 403), caps (≤50 turns, idle 7 days, question ≤2000 chars) with distinct 422 codes + atomic turn increment, follow-up window (last 6 turns ≤1500 cl100k tokens), retrieval query = current + previous SANITIZED question (uses task 4), GET /api/sessions/{id}.
Acceptance: R4.S1, R4.S2, R4.S3 pass · Verify: `pytest backend/tests/test_sessions.py -q` · Depends: 3, 4 · Files: backend/src/taxdome_qa/store/d1.py, backend/src/taxdome_qa/api/sessions.py, backend/tests/test_sessions.py · Req: R4

### 6. Retrieval + Workers AI adapters + single-pass answer + fallback — risk: normal, size: M
- [x] Searcher adapter (FTS5 BM25 + bge-m3 cosine + RRF, top 5 by RRF, ≤2/article), ChatModel/Embedder adapters (Workers AI REST, CHAT_MODEL default gemma-4-26b-a4b-it), RAG pipeline (sanitize → retrieve → abstention gate on top cosine vs threshold calibrated on a labelled split separate from gold → answer ≤600 tokens → SSE sources/token/abstention/error/done); primary chat failure BEFORE first token → retry once with CHAT_FALLBACK_MODEL (glm-4.7-flash); fallback fails or primary fails after streaming → SSE error, no partial Turn; D1 write failure after done → answer delivered, stdout authoritative, post-done error event, best-effort retry.
Acceptance: R5.S1, R5.S2, R5.S6 pass · Verify: `pytest backend/tests/test_retrieval.py backend/tests/test_pipeline.py -q` · Depends: 1, 5 · Files: backend/src/taxdome_qa/retrieval/hybrid.py, backend/src/taxdome_qa/llm/workers_ai.py, backend/src/taxdome_qa/rag/pipeline.py, backend/tests/test_retrieval.py, backend/tests/test_pipeline.py, eval/gold/calibration.jsonl · Req: R5
- A7 named limit: abstention threshold calibrated on a small labelled split (cosine basis, not RRF rank); novel out-of-domain phrasings may pass (named limit → docs/known-limits.md). Differential test: calibration split labels vs gate decisions.

### 7. Guardian — risk: high, size: M
- [x] Citation validation (canonicalized URL ∈ retrieved set — strip fragment/trailing slash, lowercase scheme+host, preserve path; strip hallucinated) + payments/permissions/tax marker guard (≥1 valid citation + Advisory "not certain - verify in the article", else abstain).
Acceptance: R5.S3 pass · Verify: `pytest backend/tests/test_guardian.py -q` · Depends: 6 · Files: backend/src/taxdome_qa/rag/guardian.py, backend/tests/test_guardian.py · Req: R5
- A7 named limit classes: (a) URL canonicalization = fragment/trailing-slash/scheme-host-case rules; exotic variants may slip. (b) topic guard = keyword/category markers; novel phrasings may miss. Differential tests vs a URL-variant set and labelled sensitive questions (ground truth = human-labelled). → docs/known-limits.md.
- TDD (risk: high): expected RED — guardian absent; test expects hallucinated URL stripped, trailing-slash variant matched, sensitive no-citation abstained.

### 8. Circuit breakers + guardrails — risk: high, size: M
- [x] Per-upstream CircuitBreaker (Workers AI chat, embeddings, D1): CLOSED→OPEN on 5 consecutive failures or >50% errors over ≥10 requests/30 s (counted = 5xx/timeout/connection; 429 excluded → fallback retry), fail fast (chat→fallback/error, embeddings OPEN→SSE error, D1→best-effort), lazy HALF_OPEN probe on next request after 30 s cooldown, CLOSED on success; transitions logged + spanned. Guardrails: prompt isolation (question is data, no tool exposure, no system-prompt leak), injection detector → explicit refusal (`abstention` reason=`injection_detected`, recorded in Trace), per-request ≤600 output tokens, spend cap (D1 SUM(query_events.cost) MTD, bounded staleness ≤60 s; alert 80%, hard 100% → 503).
Acceptance: R12.S1, R12.S2, R12.S3 pass · Verify: `pytest backend/tests/test_breaker.py backend/tests/test_guardrails.py -q` · Depends: 6 · Files: backend/src/taxdome_qa/rag/breaker.py, backend/src/taxdome_qa/rag/guardrails.py, backend/src/taxdome_qa/api/spend.py, backend/tests/test_breaker.py, backend/tests/test_guardrails.py · Req: R12
- A7 named limit class: injection detection = pattern/heuristic (override phrases, prompt-leak requests) + prompt isolation; novel injections may evade the detector (named limit → docs/known-limits.md). Differential test vs a labelled injection probe set (ground truth = human-labelled injections, not the detector's model).
- TDD (risk: high): expected RED — breaker/guardrails absent; test expects OPEN after threshold (min sample, 429 excluded), lazy HALF_OPEN probe, embeddings-OPEN error, injection probe → refusal reason=injection_detected (never overrides/leaks), spend 503 at 100%.

### 9. Load limits + availability + latency — risk: normal, size: S
- [x] asyncio.Semaphore(20) + global token bucket (2 rps, burst 20) → 429 + Retry-After; cold-start ≤60 s (slim image, index load at boot); business-hours keep-warm cron + 07:55 UTC pre-warm; k6 ramp ≤2 rps holds 20 streams; measure retrieval/ttft/total p95 warm against the deployed service.
Acceptance: R6.S1, R6.S2, R5.S5 pass · Verify: `pytest backend/tests/test_limits.py -q && k6 run scripts/load.js` · Depends: 6, 8 · Files: backend/src/taxdome_qa/api/limits.py, deploy/wrangler.jsonc, scripts/load.js, backend/tests/test_limits.py · Req: R6, R5
- NFR measurement: cold start = CF dashboard/wrangler tail sleep→/health-200 timestamp; latency = k6 against the deployed warm URL. R6.S2 and R5.S5 (CF-observed) lock at Checkpoint 13-14; local rate logic at 7-9.

### 10. Gold set + eval runner — risk: normal, size: M
- [x] Author 60 GoldQuestions (50 in-corpus across payments/permissions/tax/how-to + 10 out) with reference answers/expected citations/topics; `python -m eval.run` with fixed judge JUDGE_MODEL=glm-5.3 + pinned rubric: acceptable ≥85%, citation precision ≥90% (denominator 50), abstention ≥9/10, advisory coverage 100% on sensitive, retrieval/ttft/total p95, cost; human spot check reported outside exit code; CHAT_MODEL quality-switch fallback to gpt-oss-120b (D015).
Acceptance: R9.S1, R9.S2, R9.S3 pass · Verify: `python -m eval.run --local` · Depends: 6, 7, 8, 9 · Files: eval/gold/questions.jsonl, eval/run.py, eval/metrics.py, eval/judge.py, eval/tests/test_eval.py · Req: R9

### 11. Tracing + feedback + analytics + retention + contract refresh — risk: normal, size: M
- [x] Trace/Span writes per turn (sanitize/retrieve/gate/answer/guard/store/breaker, each created_at) to D1 + structured stdout JSON (no raw question text; agentId allowed); POST /api/feedback (comment sanitized); query_events analytics (cost feeds the spend cap); `python -m eval.export_events` JSONL/CSV; nightly 30-day retention DELETE Worker cron handler; re-dump contracts/openapi.json after the final route change + regenerate frontend types.
Acceptance: R7.S1, R7.S2, R7.S3 pass · Verify: `pytest backend/tests/test_tracing.py backend/tests/test_feedback.py -q && python -m eval.export_events --dry-run && bash scripts/check-openapi-drift.sh` · Depends: 5, 6 · Files: backend/src/taxdome_qa/store/tracing.py, backend/src/taxdome_qa/api/feedback.py, eval/export_events.py, deploy/retention-cron.ts, backend/tests/test_tracing.py, backend/tests/test_feedback.py, contracts/openapi.json · Req: R7

### 12. Chat web UI — risk: normal, size: M
- [x] React + assistant-ui chat (useExternalStoreRuntime over the SSE contract), login form + Bearer + 401→login, source links, thumbs-down + comment, multi-turn thread + new-session control, openapi-fetch generated client; regenerate types from the final contract.
Acceptance: R8.S1, R8.S2, R8.S3 pass · Verify: `cd web && tsc --noEmit && vitest run && npx playwright test` · Depends: 6, 11 · Files: web/src/App.tsx, web/src/runtime.tsx, web/src/Login.tsx, web/src/api/client.ts, web/src/App.test.tsx, web/e2e/chat.spec.ts · Req: R8

### 13. Deploy to Cloudflare + cost — risk: high, size: M
- [x] Production Dockerfile (index baked), wrangler.jsonc (Container + Workers Static Assets + D1 binding + crons), `wrangler d1 migrations apply` (scaffold owns 0001; add 0002+ only for schema changes), idempotent `wrangler deploy` to a public URL resolved from wrangler output, secrets via env/`wrangler secret` (never committed), reviewer password by email (D009), `wrangler tail`/dashboard logs, cost_estimate.py using D015/D019/D020 pricing (incl. fallback + judge) ≤$75.
Acceptance: R10.S1, R10.S2, R10.S3 pass · Verify: `wrangler deploy && wrangler deploy && curl -sf "$(wrangler deployments status --json | python -c 'import sys,json;print(json.load(sys.stdin)["url"])')/health" && python scripts/cost_estimate.py` · Depends: 9, 11, 12 · Files: deploy/Dockerfile, deploy/wrangler.jsonc, scripts/cost_estimate.py, .github/workflows/deploy.yml · Req: R10
- TDD (risk: high): expected RED — deploy config absent; idempotency (deploy twice) + gitleaks secret scan fail before wiring.

### 14. Docs + proposal + cut matrix + prompts — risk: normal, size: M
- [x] ≤3-page proposal.md (≤1500 words proxy; audience/problem, verifiable FR+NFR, how we know it worked, rollout/handoff, risks/assumptions/open questions), docs/service.md, docs/runbook.md (rebuild corpus → eval → redeploy, no manual UI), docs/known-limits.md (conscious cuts + A7 named limits + production gaps), docs/agent-prompts.md. Our own words; never quote .context/.
Acceptance: R11.S1, R11.S2, R11.S3 pass · Verify: `bash scripts/check-docs.sh` · Depends: 10, 13 · Files: proposal.md, docs/service.md, docs/runbook.md, docs/known-limits.md, docs/agent-prompts.md, scripts/check-docs.sh · Req: R11
- Docs-trivial: the Coordinator may edit inline (inline-gate); gates + full reviewer still run.

### Checkpoint after tasks 1-3
- [x] gates green · corpus rebuilds from snapshot (chunk count matches committed manifest) · auth login/401/fail-fast/login-rate-limit work · local anomaly guard refuses degraded swap · locked tests GREEN: R1.S1–S3, R2.S1, R3.S1–S3 · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance

### Checkpoint after tasks 4-6
- [x] gates green · sanitizer ships before consumers · first end-to-end answer (walking skeleton): agent-scoped session → sanitized retrieve → cosine-threshold abstain/answer ≤600 tokens → SSE; primary pre-token failure → fallback once → error; store failure → best-effort · locked tests GREEN: R5.S4, R4.S1–S3, R5.S1, R5.S2, R5.S6 · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance

### Checkpoint after tasks 7-9
- [x] gates green · guardian cite-or-abstain · breakers OPEN/HALF_OPEN/CLOSED (min sample, 429 excluded, embeddings-OPEN error, lazy probe) · injection guardrail · spend cap · local 429 over limits · locked tests GREEN: R5.S3, R12.S1–S3, R6.S1 · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance

### Checkpoint after tasks 10-12
- [x] gates green · eval exit 0 (≥85%/≥90%/≥9/10/advisory 100%, judge glm-5.3) · trace/feedback/export · contract re-dumped + types regenerated · web chat multi-turn + login/401 · locked tests GREEN: R9.S1–S3, R7.S1–S3, R8.S1–S3 · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance

### Checkpoint after tasks 13-14
- [x] gates green · idempotent deploy to public URL · CF-observed nightly refresh (workflow_dispatch evidence) + cold start · docs/proposal complete · locked tests GREEN: R2.S2, R6.S2, R10.S1–S3, R11.S1–S3; **R5.S5 = documented accepted genuine gap (D025/D026)** — warm-latency NFR not met at sustained 2 rps (upstream Workers AI bound, account-max instance), single-stream meets budgets, real values in docs/evidence/latency-warm.json, locked test stays RED · reviewed by the Coordinator's fresh adversarial reviewer, then auto-advance

## Testing Strategy
Unit (pytest): retrieval RRF ranking (top 5, ≤2/article), cosine-threshold abstention calibrated on eval/gold/calibration.jsonl (separate from the 60 gold), citation canonicalization + validation, PII sanitizer (before consumers), topic guard, output ≤600-token cap, JWT issue/verify/login-rate-limit, session caps + atomic increment + agent-scoped read, rate limiter (burst 20), circuit-breaker state machine (min sample ≥10, 429 excluded, embeddings-OPEN error, lazy HALF_OPEN probe), labelled injection probe set → refusal reason=injection_detected, spend-cap 503 from D1 MTD SUM, chat pre-token fallback retry, store-failure best-effort. Integration: D1 store adapter against local `wrangler d1 --local`/miniflare (sessions/turns/traces/spans/feedback/events, retention DELETE by created_at, spend SUM), SSE pipeline end-to-end with a mock ChatModel incl. primary-5xx→fallback→error and post-done store failure. E2E (Playwright): login → ask → streamed answer + sources → follow-up → thumbs-down → new session → 401 re-login. Load (k6 scripts/load.js against the deployed warm URL): ramp ≤2 rps holds 20 streams, 25 concurrent → 429; retrieval p95 ≤300 ms, ttft ≤2 s, total p95 ≤10 s. NFR measurement methods: cold start = CF dashboard/wrangler tail sleep→/health-200 timestamp ≤60 s; nightly CI duration = job log elapsed ≤15 min (or workflow_dispatch run + schedule grep); latency = k6 warm deployed. Eval: 60-question gold runner, fixed judge glm-5.3 + pinned rubric (acceptable ≥85%, precision ≥90% over 50 in-corpus, abstention ≥9/10 over 10 out, advisory 100% on sensitive, cost); human spot check on 10 reported outside the exit code. TDD on risk: high tasks 1 (parser differential vs committed manifest), 3 (auth RED 501→200/401/429), 4 (sanitizer differential vs labelled PII corpus), 7 (guardian differential vs labelled corpora), 8 (breaker/injection/spend RED), 13 (deploy idempotency + secret scan). Invariants (qa-service), each with a guard + a failing test: every product route requires a valid JWT (agentId only from verified claims); no raw question text or CLIENT PII appears in stdout or logs (pseudonymous agentId exempt, only SanitizedQuestion stored); every Answer Citation canonicalized URL is a member of the retrieved chunk URL set; a payments/permissions/tax Answer always carries ≥1 valid Citation + Advisory or abstains; a Session is readable only by its owning agentId (cross-agent GET → 403); user question text never overrides the system prompt, the agent answers only from retrieved context and session history, detected injection is refused with reason=injection_detected, and the system prompt never leaks (labelled injection probe). A7 named limit classes on tasks 1, 2, 4, 6, 7, 8 recorded on their task lines and shown at the Phase 4 gate.

## Discovered Tasks
(empty until execution finds work the change did not cover)