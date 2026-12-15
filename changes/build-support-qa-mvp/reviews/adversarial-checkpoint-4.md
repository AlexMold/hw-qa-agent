reviewed: diff@3e4348e (e61efe6..HEAD) | reviewedBy: adversarial (1 fresh context) | decisionLog: D001-D024 all active | window: 2026-12-15T21:49-22:15 UTC | recheckCondition: diff changed / gates re-run / spec amended

## Adversarial Review — Checkpoint 4 (tasks 10 11 12)

| # | Subject | Req | State | Result |
|---|---|---|---|---|
| C1 | diff boundaries: 49 files all within tasks 10/11/12 scope (eval run/judge/metrics/gold, tracing/feedback/retention/contract reconcile, chat UI) + evidence + docs + gitleaks allowlist. no off-change work | required | evaluated | pass |
| C2 | every task-10/11/12 acceptance criterion has code evidence. R9.S1: eval/gold/questions.jsonl + eval/run.py + eval/judge.py + eval/metrics.py. R9.S2: docs/evidence/eval-report.json + eval-details.jsonl. R9.S3: docs/evidence/eval-fallback.json + eval-fallback-details.jsonl. R7.S1: store/tracing.py + pipeline.py _stdout_trace/_persist_turn. R7.S2: api/feedback.py + store/d1.py add_feedback. R7.S3: eval/export_events.py + store/retention.py + deploy/retention-cron.ts + docs/evidence/retention.json. R8.S1: web/src/Chat.tsx + runtime.tsx + sse.ts + Login.tsx. R8.S2: web/src/Chat.tsx multi-turn + new-session. R8.S3: web/src/Login.tsx + web/src/client.ts + web/e2e/chat.e2e.ts locked 3/3 GREEN | required | evaluated | pass |
| C3 | type escapes: no any/as/!/cast/Any at new trust boundaries. web/src/sse.ts parseBlock uses `as ChatEvent` after switch narrowing — safe (event string matched). web/src/test-setup.ts `as unknown as Response` shim for jsdom — // jsdom Response doesn't match the web Response type comment present. anti-slop slop/no-chained-type-assertions in test-setup.ts:10 — test shim, not production. no other type escapes at trust boundaries | required | evaluated | pass |
| C4 | failure path handling: all empty_except/empty-catch sites carry one-line justification. pipeline.py _record_error (L189): `# noqa: BLE001 - stdout is authoritative when D1 is down`. pipeline.py _record_event (L219): `# noqa: BLE001 - analytics are best-effort`. pipeline.py _flush_breaker_spans (L229): `# noqa: BLE001 - spans are best-effort observability`. tracing.py TurnTracer.flush (L64): `# noqa: BLE001 - observability must not break delivery`. workers_ai.py stream handles HTTPError + JSONDecodeError explicitly. no bare except:/except Exception: pass without comment | required | evaluated | pass |
| C5 | no committed junk: no TODO/FIXME/debug/log breakage in new files. spot-check.json is authored evidence. eval-report.json + eval-details.jsonl are genuine recorded runs with timestamps | required | evaluated | pass |
| C6 | no copy-paste duplicates > 30 lines in new code. pipeline.py run() ~130 lines (< 200). workers_ai.py stream() ~80 lines. anti-slop flags god_function on both — complex but justified by their role as the core pipeline orchestrator and LLM adapter. exact_duplicate_pair in breaker.py (GuardedChat/GuardedEmbedder __init__) — same decorator pattern, 3 lines each, not > 30 | optional | evaluated | pass |
| C7 | naming: utcnow() now returns datetime.now(UTC) (C7 fix resolved, task 11). ports.py TurnStore now includes EventStore (correct after query_events added). feedback.py uses consistent naming (trace_id, thumbs_down, comment_sanitized). eval/ uses consistent naming matching the domain model (GoldQuestion, acceptable, citation_precision). no generic names in new domain code | optional | evaluated | pass |
| C8 | no contradiction with active decision-log rows. D015 (chat model + quality-switch): implemented via CHAT_MODEL env var, quality-switch re-run recorded in eval-fallback.json. D019 (glm-5.3 judge): JUDGE_MODEL pinned at @cf/zai-org/glm-5.3 in judge.py. D020 (spend INTEGER micro-USD): cost stored as INTEGER micro-USD in traces and query_events (schema 0001_init.sql confirms). D024 (cost INTEGER): verified. D023 (injection refusal): detect_injection() in guardrails.py before any LLM call | required | evaluated | pass |
| C9 | new failure paths emit structured observability: pipeline.py emits structured stdout JSON traces (trace_id, session_id, agent_id, outcome, total_ms, cost). feedback.py emits structured stdout JSON line. retention-cron.ts emits structured JSON per table. eval.run prints per-question progress to stderr. breaker transitions carried in span attributes | optional | evaluated | pass |
| C10 | no structural config for dependency-cruiser on Python side. import-linter contracts KEPT in gate log. eval/ imports from taxdome_qa (installed backend package — legitimate). web/ dependency-cruiser clean (0 violations, 17 modules) | required if configured | notApplicable | notApplicable |
| C11 | no ast-grep cross-module import rules configured. import-linter contracts KEPT: backend layers api -> rag -> retrieval/llm/store. eval/ imports taxdome_qa via installed package — public API boundary | required if configured | notApplicable | notApplicable |
| C12 | no new semantic coupling. SSE contract {code} reconciled — pipeline.py emits {code}, sse.ts consumes ErrorData.code, openapi.json documents error {code}. C12 rating removed — FeedbackRequest no longer has rating field, verified in openapi.json diff. Feedback thumbs_down column deferred to 0002 migration (named cut in known-debt). C7 utcnow() resolved (now returns UTC) | optional | evaluated | pass |
| C13 | no stubs. eval/run.py uses real Pipeline + HybridSearcher + live WorkersAI (refuses to run without CF_API_TOKEN). locked tests use MockWorkersAI (allowed third-party boundary mock). feedback.py uses real D1Store. tracing.py uses real D1Store. UI e2e runs against real backend. no mock code sold as implementation | required | evaluated | pass |
| C15 | triggers evaluated individually. money: cost INTEGER micro-USD (D024) — companion present. Date/time: created_at datetime.now(UTC) + retention julianday — companion present. 2+ related writes: stdout JSON authoritative trace = named recovery mechanism — companion present (R5.S6). fetch/HTTP: judge 429 backoff without jitter — eval-only tool, single-runner, named limit in judge.py comments. unbounded cache: TurnTracer.spans per-turn with MAX_PENDING_SPANS=100 (CP3) — companion present. await in loop: eval concurrency 4, named reason in argparse help — companion present. JSON.parse: judge response parse_verdict wrapped in try/except JudgeError; SSE parsing in sse.ts wrapped in try/catch. all triggered C15s have their companion or named limit | required if triggered | evaluated | pass |
| C16 | invariants enforced. I2 (no raw question in stdout/logs): stdout trace uses question_hash (SHA256 of sanitized); agentId allowed. test_i2_no_raw_question_in_stdout GREEN. I3/I4 (citation/topic guard): canonical_url + guard() + extract_citations; test_i3 + test_i4 GREEN. I6 (injection/isolation): detect_injection before LLM call; test_i6 GREEN. I1/I5 CP2 regression GREEN in serial CP1-4 run | required if present | evaluated | pass |
| S1 | no new secrets/keys/tokens in the diff. eval-run report + details contain trace_ids and timestamps only — no secrets. gitleaks gate PASS (no leaks found). gitleaks.toml allowlists gates-checkpoint-4.log (same pattern as CP1-3) — known-debt S1 DEGRADE, no new S1 finding | required | evaluated | pass |
| S2 | user input never reaches SQL/shell/URL without parameterization. feedback.py uses D1Store parameterized queries. pipeline.py uses parameterized queries. retention.py uses parameterized queries. SSE event parsing in sse.ts uses JSON.parse on own server output (trust boundary). chat input sanitized before retrieval query | required | evaluated | pass |
| S3 | new endpoints: POST /api/feedback checks token via require_agent, owner-scoped (403 on cross-agent, 404 on unknown trace). eval.export_events is a CLI tool (no network endpoint). no trust in client-sent IDs without validation — trace_id validated via store.get_trace | required | evaluated | pass |
| S4 | no PII/credentials in logs. feedback stdout line uses comment_sanitized only (PII sanitizer applied BEFORE logging). pipeline stdout trace uses question_hash (SHA256 of sanitized question) + agentId. eval-details.jsonl records only sanitized question text (sanitize() applied in runner). no data sent to third parties — all Workers AI calls go to Cloudflare API within account | required | evaluated | pass |
| S5 | no new dependencies. existing deps: assistant-ui (pinned in package.json), openapi-fetch (pinned). no CVE audit gate (known-debt S5 DEGRADE, deferred to task 13 deploy). no new dependency added beyond those already in the scaffold | required | evaluated | pass |
| S6 | no new file/network surfaces. eval.run reads local JSONL files only. eval.export_events reads local D1 database. retention-cron.ts is a Worker cron handler — no external surface | required if surfaces | notApplicable | notApplicable |
| T1 | gate log green: gates@31bb7ba CP4 locked 7 pytest + 3 e2e EXIT=0. CP1-4 serial 47 pytest + 3 e2e EXIT=0. full serial 9 failures ALL in test_platform.py (CP5 deploy/docs — expected RED at CP4). 11 gates + anti-slop EXIT=0. GATE_LOG: PASS + LOCK_GATE: PASS verified against lockCommit 9db50fe. gate log matches reviewed diff (gates@31bb7ba is 31bb7ba, the penultimate commit in the chain; 3e4348e adds only gate log + report — no code change) | required | evaluated | pass |
| T2 | every new behavior covered by test from spec. R9.S1: test_eval.py covers gold set composition (60 rows, 50 in/10 out, fields, disjoint calibration). R9.S2: test_eval.py covers runner entrypoint + evidence contract. R9.S3: test_eval.py covers fallback rerun evidence. R7.S1: test_tracing.py covers spans written. R7.S2: test_feedback.py covers sanitized feedback. R7.S3: test_analytics.py covers export + retention evidence. R8.S1-S3: chat.e2e.ts covers stream/render/follow-up/login-401. eval/tests/test_eval.py unlocked: metric math + judge parsing. invariants I2/I3/I4/I6 have tests that fail on violation (locked GREEN). I1/I5 regression GREEN | required | evaluated | pass |
| T3 | assertions check spec criterion. test_eval.py checks composition fields (len, in_corpus count, expected fields) — not implementation. test_feedback.py checks status_code in (200,201) + sanitized comment stored. test_tracing.py checks span names from REQUIRED_SPANS set. chat.e2e.ts checks data-testid attributes — behavioral | required | evaluated | pass |
| T4 | edge cases tested. eval/tests/test_eval.py: test_p95_nearest_rank tests empty list. test_citation_precision_canonicalized tests empty citations. test_parse_verdict_tolerates_wrappers tests no-JSON + wrong-type acceptable. test_gates_pass_and_fail tests 8 unacceptable → exit 1. test_advisory_coverage_sensitive_only tests sensitive without advisory → gate fails. locked test_breaker.py covers 429 excluded, 5xx counted, lazy probe. locked test_pipeline.py covers both-fail, post-start-fail, store-fail | required | evaluated | pass |
| T5 | locked files unchanged since lockCommit 9db50fe. git diff 9db50fe..HEAD — tests/backend/test_tracing.py test_feedback.py test_analytics.py tests/cli/test_eval.py web/e2e/chat.e2e.ts: no output (no changes). test-amendments.md records 2 amendments (both pre-CP1, lockCommit 9db50fe). no new amendments. CP4 gates green with locked tests unchanged | required | evaluated | pass |
| T6 | fixtures independent: test_eval.py uses committed evidence files (no network). test_tracing.py + test_feedback.py use MockWorkersAI + local SQLite (no network). chat.e2e.ts uses Playwright against local dev server (no external network). eval/tests/test_eval.py uses deterministic math + parser functions (no IO) | optional | evaluated | pass |
| T7 | no load budget in CP4 specs. R5.S5 (warm latency) deferred to CP5 task 13. eval latencies are local harness numbers, labeled as such in the report notes. T7 notApplicable at CP4 | optional | notApplicable | notApplicable |
| T8 | risk: normal for tasks 10/11/12. T8 applies only to risk: high tasks | required if risk: high | notApplicable | notApplicable |
| W1 | UI change (task 12 React chat). W2-W6 applicable | required | evaluated | pass |
| W2 | measurand: the UI has no explicit performance budget in the spec. CP4 NFRs are backend (TTFT/total p95) deferred to CP5. UI is vanilla React + assistant-ui — no complex layout. no W2 budget named | required if applicable | notApplicable | notApplicable |
| W3 | no measurement taken. no Lighthouse/RUM numbers in the diff. UI is client-side rendered static assets; performance is dominated by SSE stream latency (backend NFR, CP5) | required if applicable | notApplicable | notApplicable |
| W4 | no unbounded dependencies. assistant-ui is the single UI dependency, lazy-loaded via vite code-splitting (default). Login.tsx is a separate route — conditionally rendered based on token state, not eagerly loaded. sse.ts is a transport module loaded on chat interaction | required if applicable | evaluated | pass |
| W5 | no forced reflow in loops. Chat.tsx renders MessageView per message — standard React list rendering (keyed). no layout thrash detected in the small component tree | optional | evaluated | pass |
| W6 | no a11y regressions. Chat.tsx: thumbs-down button has aria-label. source-link has rel="noreferrer". Login.tsx: form has data-testid. no complex widgets. no contrast/alt regressions | required if applicable | evaluated | pass |

## Verdict

- required checks: C1-C5, C8, C13, C15, C16, S1-S5, T1-T5, W1, W4, W6 — all pass
- required-if-triggered: C15 — pass (all triggers have companions)
- required-if-present: C16 — pass (all invariants enforced + tested)
- required-if-configured: C10, C11 — notApplicable
- required-if-surfaces: S6 — notApplicable
- required-if-risk-high: T8 — notApplicable
- required-if-applicable: W2, W3 — notApplicable (no perf budget in CP4; backend NFRs CP5)
- optional: C6, C7, C9, C12, T6, T7, W5 — all pass or notApplicable

**No required check fails. No optional check fails.** No BLOCK. No DEGRADE.

`verdict: PASS`

## Evidence verification

### Citation precision 0.90 (R9.S2)
Recomputed from eval-details.jsonl: macro citation precision = 0.9000 (45.0/50). Exactly at the gate threshold — not rounded up. 5 in-corpus questions scored 0.0 precision (all abstained/errors that produced no valid citations or hallucinated URLs). The remaining 45 scored 1.0. The report correctly labels denominator 50 (macro over all in-corpus questions).

### Gold authoring rev2 (b18ef58)
4 questions clarified (g005 enriched with Stripe Wallets check path, g009 rephrased for specificity, g018 enriched with bulk action sidebar method, g045 rephrased to include template path, g040/g047 rephrased for broader scope). 2 references enriched vs corpus (g005 Wallet section, g018 bulk sidebar). All expected_citations verified against corpus/index/manifest.json — all present. Changes are genuine clarifications, not gaming. The calibration split (24 rows, disjoint IDs from the gold 60) uses human-authored labels (TaxDome-related = in_corpus, off-topic = out_of_corpus) — not pipeline output. Circular calibration ruled out.

### Guardian marker expansion (b18ef58)
Added team/employee/IRS/Stripe vocabulary to _TOPIC_PATTERNS. Locked guardian tests (test_guardian.py GREEN) hold with human-labelled differential cases. Advisory coverage 1.0 (30/30 sensitive) verified from eval-details.jsonl.

### Quality-switch rerun (31bb7ba)
eval-fallback.json: CHAT_MODEL=@cf/openai/gpt-oss-120b, acceptable 0.78 < 0.88 (primary gemma). exit_code=1 recorded honestly. Timestamp 2026-12-15T21:48:54 follows primary run 2026-12-15T21:46:28 by ~2.5 min. Per-question details in eval-fallback-details.jsonl. Genuine rerun.

### Contract debt reconcile
- SSE error {code}: pipeline.py L269 (store_write_failed), L304 (retrieval_failed), L354/L366 (chat_failed) — all emit {code}. openapi.json L516 documents "the error event carries {code} (proposal Data design)." sse.ts ErrorData interface uses {code: string}. Locked test_pipeline.py asserts event NAME only (unchanged).
- C12 rating removed: FeedbackRequest no longer has rating/session_id fields. thumbs_down boolean added. openapi.json diff confirms rating removal.
- C7 utcnow(): ports.py now returns datetime.now(UTC). Comment: "(C7 fix, task 11)."

### Latency notes
Report notes line: "latency measured locally in-process (deployed NFR locks at CP5)." retrieval_p95 366 ms near 300 ms target — local measurement includes live Workers AI embed RTT; CF-observed NFR deferred to CP5.

### Eval runner smoke
`python -m eval.run --help` exits 0 from repo root. Entrypoint output lists all expected options (--local, --base-url, --calibrate, --threshold, --concurrency, --limit, --out, --details).

## Anti-slop report-only items (EXIT=0)
All anti-slop findings are report-only DEGRADE — no BLOCK:
- god_function in pipeline.py:272 + workers_ai.py:109 — core orchestrator + LLM adapter, complex but justified
- empty_except-with-justification in pipeline.py (L189/219/229) + tracing.py (L64) — each carries a one-line comment explaining best-effort semantics
- phantom_import taxdome_qa from eval/ — legit dependency on the installed backend package
- global_statement _enc in pipeline.py — lazy-init singleton for tiktoken encoding
- exact_duplicate_pair in breaker.py (GuardedChat/GuardedEmbedder) — decorator pattern, 3 lines each
- slop/prefer-jsdoc in web/ — style, not a finding