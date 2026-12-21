Review only — do not edit files, do not commit, do not run the implementation.
Do not spawn reviewers or subagents of your own; if another pass is needed, recommend it in your report.
Keep every file you write inside the repo, scratch and reports included.
Repo: /workspace/taxdome-help-qa. Checkpoint 3 = tasks 7, 8, 9 of changes/build-support-qa-mvp/tasks.md (change type: API/UI). Diff: git diff 533952127a910fa54f4c81a4836df06f75dd0cf8..HEAD (HEAD=af9418e; commits c550548 guardian, 5f21195 breakers+guardrails+spend, a676caa limits+availability, 68787db known-limits A7, 7d764e8 gate log+gitleaks allowlist, f1de3df build-stop-3, af9418e gate log stale-log correction). Focus line-by-line on backend/src/taxdome_qa/{rag/guardian.py,rag/breaker.py,rag/guardrails.py,api/spend.py,api/limits.py,api/__init__.py,ports.py,store/d1.py,rag/pipeline.py}, deploy/wrangler.jsonc, contracts/openapi.json, web/src/api/generated/schema.ts, docs/known-limits.md. backend/tests/* are UNLOCKED unit tests (allowed).
Gate log: changes/build-support-qa-mvp/reviews/gates-checkpoint-3.log (gates@f1de3df green: 13/13 CP3 locked + 40/40 serial CP1-3 + 11 gates + anti-slop EXIT=0; red@5339521 precedes/ancestor). GATE_LOG: PASS and LOCK_GATE: PASS (20 locked paths clean against lockCommit 1688376) already Coordinator-verified — judge T1 from the log, spend tokens on T2-T8 and the other rubrics.
Read changes/build-support-qa-mvp/proposal.md, tasks.md (tasks 7-9 + A7 named-limit notes), delta specs/qa-service/spec.md (R12 guardian, R6 load, Invariants I1-I6), living specs/scaffold/spec.md, docs/decision-log.md (active D001-D024, esp. D019/D020/D024), docs/known-limits.md, references/fix.md (rule E) first.
API/UI: read test-lock.json (lockCommit=1688376, redCommit=7d740e3), reviews/gates-tests.log, reviews/test-amendments.md — T5/T8 judged from them.

You are the adversarial reviewer (1 fresh context). Run EVERY check in all four rubrics below.
Bias: disprove. Start from what the task claims and try to break it; approval is what survives, not the goal.

CP3-SPECIFIC CONTEXT (scrutinize hardest):
- GUARDIAN (task 7, R5.S3/I3/I4): canonical_url membership in the retrieved set (strip fragment + trailing slash, lowercase scheme+host, PRESERVE path/query); hallucinated/external URLs stripped. Sensitive-topic (payments/permissions/tax) marker guard over question + cited article titles/URL paths (NOT full chunk text — whole corpus is a tax product): ≥1 valid citation → Advisory "not certain - verify in the article" streamed within the ≤600 cl100k token budget; no valid citation → abstention sensitive_no_citation (I4 cite-or-abstain). canonical_url/extract_citations moved from pipeline.py and re-exported (callers unchanged). A7 named limits (docs/known-limits.md): exotic URL variants may slip; keyword topic guard novel phrasings may miss. Differential tests vs URL-variant set + labelled sensitive questions — verify ground truth is human-labelled, NOT the guard's own output (a test that labels with the guard is circular).
- BREAKERS (task 8, R12.S1-S3/I6): per-upstream CircuitBreaker (chat shared by primary AND fallback, embeddings, D1). CLOSED→OPEN on 5 consecutive counted failures OR >50% errors over ≥10 requests/30 s. Counted = 5xx/timeout/connection; 429 AND other 4xx EXCLUDED (429 → R5.S6 fallback retry). OPEN fails fast (BreakerOpen). Lazy HALF_OPEN probe on next request after BREAKER_COOLDOWN_SECONDS (default 30, test seam 1), ONE probe at a time, success→CLOSED failure→OPEN. Transitions logged (breaker_transition JSON) + spanned. Consumer abandonment (token cap/disconnect) is NOT a health signal. Embeddings OPEN → SSE error. D1 OPEN/down → best-effort degraded session prep, answers still delivered. Verify the concurrency: one-probe-at-a-time under concurrent requests, the 30 s window counting, the 429 exclusion.
- GUARDRAILS (task 8): pattern/heuristic injection detector (override phrases, prompt-leak requests, persona hijack) → abstention reason=injection_detected BEFORE any LLM call, recorded in Trace (outcome injection_detected). Prompt isolation backstop (question is DATA, no tool exposure, system prompt forbids revealing/paraphrasing itself). A7 named limit: novel injections may evade the heuristic. Differential test vs labelled injection probe set — ground truth human-labelled injections, NOT the detector's model (circular test = finding).
- SPEND CAP (task 8, D020/D024): api/spend.py reads D1 SUM(query_events.cost) MTD (INTEGER micro-USD; substr(created_at,1,7) matches D1 ISO + SQLite datetime('now')), bounded staleness ≤60 s per instance, alert 80% ($60) on fresh read, hard 100% ($75 = 75000000) → 503 budget_exceeded, read failure → last known value. EventStore.mtd_spend added to ports + D1 adapter. Verify INTEGER arithmetic (no float drift at the 75M threshold), the MTD month boundary, the staleness bound, the degrade-on-read-failure.
- LIMITS (task 9, R6.S1 local): api/limits.py global TokenBucket (2 rps, burst 20, injectable clock); chat route async: bucket check + asyncio.Semaphore(20) held across the WHOLE SSE stream, released in the stream wrapper's finally → 429 + Retry-After. Blocking store/spend prep offloaded via run_in_threadpool, sync pipeline via iterate_in_threadpool (event loop responsive). Index preload at boot (best-effort, lazy fallback). Keep-warm/pre-warm crons in deploy/wrangler.jsonc (55 7 * * 1-5 pre-warm, */5 8-19 + 0 20 business-hours; scheduled /health handler is task 13). DEFERRED: deployed-service NFR measurement (k6 against deployed warm URL, cold-start CF dashboard, retrieval/ttft/total p95) — R6.S2/R5.S5 lock at Checkpoint 13-14, NOT a CP3 gap. Verify the Semaphore is released on client disconnect/error (finally), the bucket refill math, the 429 Retry-After value.
- C15 triggers: retry/breaker probe (jitter or single-process named limit); money/quantity (spend micro-USD INTEGER, never float at the threshold); Date/time (MTD month substr, breaker 30 s window, JWT UTC); 2+ related writes (breaker transition + span flush, post-done trace/event); unbounded cache (breaker request window, spend staleness cache) eviction/limit; fetch/HTTP timeout+abort; await in loop over independent items (SSE stream serial — named reason); concurrency (Semaphore held across stream, one-probe-at-a-time, atomic state transitions).
- C16 Invariants: I3 (citation canonicalization + hallucination strip), I4 (sensitive cite-or-abstain), I6 (injection guardrail / retrieved-context+history isolation) are CP3-observable — verify each enforced (type/DB constraint/guard) + covered by a failing-when-violated test. I1/I2/I5 are CP2 (regression: keep green).
- GITLEAKS ALLOWLIST: 7d764e8 adds the CP3 gate log to gitleaks.toml allowlist (test JWTs signed with the committed PUBLIC dev test secret, same pattern as CP1/CP2 — known-debt S1 scaffold-cp1). Judge S1: real secret leak vs justified public-test-secret allowlist.
- ANTI-SLOP DEGRADE rows (report-only, exit 0): judge each against C3/C4/C6/C13/C15 — optional findings = DEGRADE, required violations = BLOCK.

Each check = {subject, criterion, requirement, state: evaluated|notRun|notApplicable}. State is mandatory.
A PASS check is one row, no prose. Prose only for findings. Do not stop at the first finding.
Write findings in ASD-STE100 Simplified Technical English: one idea per sentence, 20 words max per instruction, 25 per description, active voice, one term per concept, no hedging. Copy check IDs, states, verdicts, paths, identifiers, numbers verbatim. Do not restate the rubric or the diff.
No command runs longer than 60 s (use `timeout 60`; macOS may need gtimeout). No search outside the repo.
Write ONE check table with exactly these columns: | # | Subject | Req | State | Result |
Req = required | optional | required if <condition>, copied from the rubric. NEVER put `notApplicable` in Req — for a non-applicable check Req keeps its rubric value, State=notApplicable, Result=notApplicable. Use ONLY rubric check IDs (C1-C13, C15, C16, S1-S6, T1-T8, W1-W6); do NOT invent rows (C14 is not in the rubric). Result starts with pass or fail then the finding ID; an optional finding is `fail, F<n>` (Req optional → DEGRADE), never `pass, F<n>`. Every finding sits in its row's Result. No literal pipe characters inside cells.
C15 ENCODING RULE (prior CP1/CP2 reports were voided for marking C15 `fail` while judging findings DEGRADE-level): C15 is `required if triggered`. A trigger WITHOUT companion AND WITHOUT a one-line named limit = required fail = BLOCK. BUT if the companion is present, OR a one-line named limit explains its absence, OR the approved spec explicitly allows the behavior, the check PASSES — record the reasoning, mark `pass`. Put each finding on the check whose requirement level matches your severity judgment: a defensive gap you judge minor belongs on an OPTIONAL check (C9/C6) as `fail, F<n>` → DEGRADE, NOT on required C15 as BLOCK. Do NOT mark a required check `fail` and claim DEGRADE.
Then a `verdict:` line. EXACT AGGREGATION (apply mechanically after writing rows): (1) ANY required check (Req=required, or required-if-triggered/present and triggered) with Result `fail` OR State `notRun` → BLOCK. (2) else ANY optional check (Req=optional) with Result `fail` → DEGRADE (PASS NOT allowed when any optional finding exists). (3) else → PASS. Your `verdict:` line MUST equal this formula over your own rows. Judge substance independently first, then aggregate mechanically.
Header: reviewed: <diff@commit> | reviewedBy: adversarial (1 fresh context) | decisionLog: <row IDs checked> | window | recheckCondition: diff changed / gates re-run / spec amended.
Write it to the pinned report file changes/build-support-qa-mvp/reviews/adversarial-checkpoint-3.md, then run `agents report`.
The report file is the truth; the nudge only wakes the parent.### Persona 1 — code-reviewer

| # | Check (subject: the task's diff) | Req |
|---|---|---|
| C1 | diff touches nothing outside the spec tasks and Discovered Tasks | required |
| C2 | every acceptance criterion of the task has evidence IN CODE (file/path) — not to be confused with T2 (test) | required |
| C3 | no type escapes (`any`/`as`/`!`/`cast()`/`Any`) at trust boundaries; elsewhere every new escape or suppression (`eslint-disable`, `@ts-expect-error`, `@ts-nocheck`, `# type: ignore`, `# noqa`) carries a one-line justification. Mechanical pre-filter: `scripts/slop-grep.sh <files>` | required |
| C4 | new failure paths are handled or explicitly rethrown with a comment. Fake handling is not handling: `catch { return null/undefined/[]/{} }`, `.catch(() => {})`, `except Exception: pass`, `except Exception: return None`, bare `except:` — each needs a rethrow or a one-line comment why failing here is acceptable. Mechanical pre-filter: `scripts/slop-grep.sh <files>` | required |
| C5 | no committed junk: TODO/FIXME/debug/log breakage | required |
| C6 | no copy-paste duplicates > 30 lines and no new functions > 200 lines without a reason | optional |
| C7 | naming doesn't lie (a name does what it says). Generic names in domain code — `data`, `result`, `item`, `value`, `tmp`, `handle` — are a generation-without-domain-knowledge signal (optional per D024) | optional |
| C8 | nothing in the diff contradicts an `active` decision-log row; a needed contradiction is a Discovered Task plus a superseding row, not a silent edit; a fix report carrying `bundleRow: <ID>` is checked here against the `active` rows, and `bundleRow: missing` BLOCKs. Empty log → `notApplicable` explicitly | required |
| C9 | new failure paths emit a metric or structured log (observability); no new failure paths → `notApplicable` explicitly | optional |
| C13 | no mock/stub implementations passed off as the task's implementation: tests green against a stub = not done | required |
| C10 | no new import cycles or forbidden paths in the diff, judged from the dependency-cruiser result in the gate log. No structural config (Phase 1 item 7) → `notApplicable` explicitly, adoption offer stands | required if configured |
| C11 | no reach-through into another module's internals: cross-module imports only via its public API, judged from ast-grep / dependency-cruiser rules in the gate log. No config → `notApplicable` explicitly | required if configured |
| C12 | no new semantic coupling the import graph cannot see: shared mutable state across modules, temporal coupling, knowledge of another module's internals | optional |
| C15 | plausible nonsense: the diff matches the contract and the tests are green, but a trigger from the C15 table below lacks its companion. The companion is present, or a one-line named limit explains its absence; neither = finding. No trigger in the diff → `notApplicable` explicitly | required if triggered |
| C16 | every `Invariants:` entry in the change delta holds in the diff: enforced by a type, a DB constraint, or a guard, and covered by a test that fails on violation (T2). No `Invariants:` in the delta → `notApplicable` explicitly | required if present |

#### C15 trigger table (plausible nonsense)

The dangerous class: code that satisfies the spec and passes the tests but does the wrong thing. Ask "what SHOULD be here", not "does the diff match the spec". A trigger in the diff without its companion is a finding.

| Trigger in the diff | Companion that must be present | Absence means |
|---|---|---|
| retry / backoff loop | jitter (randomized delay between attempts) | thundering herd on recovery |
| debounce / throttle | leading/trailing semantics match the spec | swapped edge fires at the wrong time |
| `.sort()` on numbers/objects | explicit comparator | default sort is lexicographic |
| money / quantity arithmetic | integer cents or a decimal type, never float | rounding drift |
| `JSON.parse` / external payload | schema validation or real error handling | unvalidated shape reaches domain code |
| Date / time arithmetic | explicit UTC / timezone handling | off-by-one across DST |
| `await` in a loop over independent items | `Promise.all` or a named reason for serial | needless latency |
| unbounded cache / Map / array growth | eviction or a size limit | memory leak |
| fetch / HTTP client call | timeout + abort | hung request pins a worker |
| 2+ related writes | transaction, or named idempotence/recovery | partial state on failure |
| offset pagination over mutable data | cursor, or a named consistency limit | skipped/duplicated rows |

### Persona 2 — security-auditor

| # | Check | Req |
|---|---|---|
| S1 | no secrets/keys/tokens in the diff | required, always block |
| S2 | user input never reaches SQL/shell/URL without parameterization/allowlist | required |
| S3 | new endpoints/data have permission checks; no trust in client-sent IDs without validation | required |
| S4 | no PII/credentials in logs, no data sent to third parties without explicit consent | required |
| S5 | new dependencies: pinned version + known CVE check | required |
| S6 | file/network surfaces (uploads, paths) are validated | required; if no such surfaces — `notApplicable` explicitly |

### Persona 3 — test-engineer

| # | Check | Req |
|---|---|---|
| T1 | gate log (`reviews/gates-checkpoint-<K>.log` per Checkpoint, `reviews/gates-ship.log` at Phase 7) green AND its `gates@<commit>` matches the reviewed diff; stale or missing log → run the suite yourself SOLO (or on an isolated database/schema) and record the command and its pasted output in your own review report file; never re-run in parallel with other reviewers on a shared test DB. Test execution is strictly serial: one worker, one test database, one app lifecycle - a locked suite run concurrently with another run is not evidence. The log also proves the changed source files were actually exercised: coverage output naming them, or a control check that fails when the change is reverted — a green suite that never loaded the diff is not evidence | required |
| T2 | every new behavior/branch is covered by a TEST from the spec's Testing Strategy — not to be confused with C2 (evidence in code); every `Invariants:` entry has a test that fails when the invariant is violated | required |
| T3 | assertions check the criterion from the spec, not implementation details | required |
| T4 | edge cases from the spec (empty input, boundary, failure path) are tested | required |
| T5 | nobody's existing tests were tweaked "to pass" without a basis in the spec. On an `API/UI` Change the Locked Test Suite is unchanged since `lockCommit` (`test-lock.json` `lockedFiles`), and every commit modifying `test-lock.json` strictly after the initial `/tests` manifest commit has a row in `reviews/test-amendments.md`. `non-API/UI` Changes skip this clause and keep plain T5 | required |
| T6 | fixtures don't depend on order/network/clock | optional |
| T7 | a load budget named in the spec (p95/p99) was exercised by a verify command; number + tool + concurrency recorded. No budget in spec → `notApplicable` explicitly | optional |
| T8 | on `risk: high` tasks: the gate log carries `red@<commit>` showing the tests failed BEFORE implementation for the right reason, and no test was edited afterwards without a spec basis (T5). On a `non-API/UI` Change that line lives in `gates-checkpoint-<K>.log`; on an `API/UI` Change the pre-implementation RED is `reviews/gates-tests.log` (`red@<redCommit>`, and `redCommit` must match `test-lock.json`). Normal tasks → `notApplicable` explicitly | required if risk: high |

### Persona 4 — web-performance-auditor

| # | Check | Req |
|---|---|---|
| W1 | applicability: is this a UI change? If pure backend — W2/W3/W4/W6 = `notApplicable` (explicitly, with rows in the report) | required |
| W2 | measurand named precisely: LCP/INP/CLS for the changed route, not "performance" | required if applicable |
| W3 | number = indication: tool (Lighthouse lab / RUM field), device/network, measurement window, delta against baseline with THE SAME tool at THE SAME point. "It got slower" without the (number, conditions, baseline) triple is a BLOCK, not DEGRADE (FPF C.16) | required if applicable |
| W4 | no unbounded dependencies in the critical path; lazy-load where the spec requires | required if applicable |
| W5 | no forced reflow in loops / layout thrash in touched UI | optional |
| W6 | no a11y regressions (alt/labels/contrast) in touched UI | required if applicable |

### Not findings (what never blocks)

A reviewer's mental fuel is limited; spend it on contracts and invariants, not taste. These are NOT required findings:

- **Formatting / style** — the gate suite's job (ESLint + Prettier). A disliked rule is changed in the linter, not blocked in the diff.
- **"Less readable" / "I would write it differently"** without a measurable (a number, a failing case, a named budget) — at most `optional` → DEGRADE. Readability is not measurable; do not block on it.
- **A different shape with the same contract and a good test** — implementation you do not fully understand is not a finding when the contract and its tests hold. Critical areas (performance, security, money) are still read line by line.
- **Consistency** IS a valid argument, but only with a cited precedent elsewhere in the project — "the project does it this way, see <path>". "Unreadable" alone is not.

Security, performance, money and contract violations stay `required` and block. This section narrows taste, never safety.
