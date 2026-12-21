Review only — do not edit files, do not commit, do not run the implementation.
Do not spawn reviewers or subagents of your own; if another pass is needed, recommend it in your report.
Keep every file you write inside the repo, scratch and reports included.
Repo: /workspace/taxdome-help-qa. Checkpoint 4 = tasks 10, 11, 12 of changes/build-support-qa-mvp/tasks.md (change type: API/UI). Diff: git diff 91f8502d656913682dcf1d42d818f69d64d09389..HEAD (HEAD=3cc0281; commits ebf2d08 red@ log, 1f1b32e tracing+feedback+retention+contract reconcile, 9dbc70e gold set+runner, 7c3dbf9 eval tuning+run-3 report, dedfd18 React UI, c4f8512 quality-switch rerun, 3cc0281 gate log+report). Focus line-by-line on eval/ (run.py, judge.py, metrics.py, gold/questions.jsonl, gold/calibration.jsonl), backend/src/taxdome_qa/{store/tracing.py,store/retention.py,api/feedback.py,rag/pipeline.py,rag/guardian.py,llm/workers_ai.py}, deploy/retention-cron.ts, web/src/{runtime.tsx,Chat.tsx,Login.tsx,App.tsx,client.ts,sse.ts}, contracts/openapi.json, docs/evidence/{eval-report.json,eval-details.jsonl,retention.json}, docs/known-debt.md. eval/tests/* and backend/tests/* and web/src/*.test.tsx are UNLOCKED unit tests (allowed).
Gate log: changes/build-support-qa-mvp/reviews/gates-checkpoint-4.log (gates@c4f8512 green: CP4 7 pytest + 3 e2e EXIT=0; CP1-4 serial 47+3 EXIT=0; full serial 9 failures ALL in tests/cli/test_platform.py CP5 recorded honestly EXIT=1 then CP1-4 subset EXIT=0; 11 gates + anti-slop EXIT=0; red@91f8502 precedes/ancestor). GATE_LOG: PASS and LOCK_GATE: PASS (20 locked paths clean against lockCommit 1688376) already Coordinator-verified — judge T1 from the log.
Read changes/build-support-qa-mvp/proposal.md, tasks.md (tasks 10-12), delta specs/eval (R9), specs/qa-service (R7), specs/web-ui (R8), living specs/scaffold/spec.md, docs/decision-log.md (active D001-D024, esp. D015 models+quality-switch, D024 cost INTEGER), docs/known-debt.md, references/fix.md (rule E) first.
API/UI: read test-lock.json (lockCommit=1688376, redCommit=7d740e3), reviews/gates-tests.log, reviews/test-amendments.md — T5/T8 judged from them.

You are the adversarial reviewer (1 fresh context). Run EVERY check in all four rubrics below.
Bias: disprove. Start from what the task claims and try to break it; approval is what survives, not the goal.

CP4-SPECIFIC CONTEXT (scrutinize hardest — the eval is the graded core):
- EVAL GENUINENESS (R9.S2): docs/evidence/eval-report.json claims a GENUINE live 60-question judged run (chat gemma-4-26b-a4b-it, judge @cf/zai-org/glm-5.3, rubric_pinned v1, threshold 0.6005, exit 0). Verify against eval-details.jsonl (per-question records): acceptable_rate 0.88 = 44/50, citation_precision 0.90 MACRO denominator 50, abstention_correct 10/10, advisory_coverage 1.0 (30/30 sensitive). CRITICAL: citation_precision is EXACTLY at the 0.90 gate (NO margin) — recompute it from eval-details.jsonl and confirm it is genuinely ≥0.90 (45/50), NOT rounded up from below. Verify the judge is the FIXED named glm-5.3 (not swapped to a lenient model), the rubric is pinned, and the numbers are a real recorded run (timestamps, per-question details, cost). The full run exceeds the 60 s suite bound — the locked test checks the committed report + --help entrypoint (sanctioned evidence pattern); do NOT re-run the full 60-question eval (costly), judge from the committed report + details + runner code. You MAY smoke `python -m eval.run --help` (timeout 45).
- GOLD AUTHORING REV2 (legitimacy): 7c3dbf9 revised 4 gold questions ("unambiguous") + enriched 2 references "vs corpus" during tuning. The gold set is OUR own authoring (locked test_eval.py checks COMPOSITION: 60 rows, 50 in/10 out, fields, disjoint calibration — not specific questions). Judge whether the revision is legitimate authoring (clarifying ambiguous questions, references accurate vs the PUBLIC corpus) vs gaming (changing questions/references to make wrong answers pass). Verify the expected_citations match real corpus URLs (corpus/ manifest), reference answers are corpus-grounded. The calibration split (24 rows, disjoint ids) tunes the threshold — verify it is labelled with human ground truth, NOT the pipeline's own output (circular calibration = finding).
- GUARDIAN MARKER EXPANSION: 7c3dbf9 expanded sensitive-topic markers (team/employee/IRS/Stripe vocabulary). Verify the labelled differential tests still hold with human-labelled ground truth (not the guard's own output). The advisory_coverage 1.0 (30/30) depends on the marker guard.
- EVAL LATENCY vs NFR: report retrieval_p95 366 ms, ttft_p95 8488 ms, total_p95 10246 ms — these are LOCAL eval-harness numbers (concurrency 4 + judge 429 backoff inflate ttft/total). The production NFR (TTFT ≤2 s, total p95 ≤10 s, R5.S5) is CF-observed and DEFERRED to Checkpoint 13-14 (deployed measurement). Do NOT block CP4 on the eval-harness latency numbers; judge whether the report honestly labels them local/harness-inflated and the deployed NFR is correctly deferred. retrieval_p95 366 ms is near the ≤300 ms target — note it (local incl. live embed RTT).
- QUALITY-SWITCH RERUN (R9.S3): c4f8512 records gpt-oss-120b acceptable 0.78 < primary gemma 0.88 (switch did NOT improve; primary kept), exit 1 recorded HONESTLY. Verify this is a genuine rerun path, not a fabricated pass.
- CONTRACT DEBT RECONCILE: 1f1b32e renamed SSE error payload {message}→{code} per the approved proposal Data Design (known-debt "contract mvp-cp2"). Verify pipeline.py now emits {code}, the locked test_pipeline.py still passes (it asserts event NAME only), and the task-12 UI consumes {code}. Also C12 (feedback rating) resolved — rating removed from the contract (verify). C7 ports.py utcnow() — check if resolved or still debt.
- TRACING (R7): stage spans sanitize/retrieve/gate/answer/guard/store/breaker per turn with created_at to D1 + structured stdout JSON. Verify NO raw question text in stdout/logs (I2; question_hash only, agentId allowed). query_events row per turn (cost feeds the MTD spend cap, INTEGER micro-USD D024). POST /api/feedback sanitized (task 4) + owner-scoped (404/403/401). eval.export_events JSONL/CSV. 30-day retention DELETE (store/retention.py + deploy/retention-cron.ts mirror) with genuine local evidence docs/evidence/retention.json (before/after counts, old_deleted, recent_kept).
- UI (R8): React assistant-ui useExternalStoreRuntime over SSE, login+Bearer+401→login, source links, thumbs-down+sanitized comment, multi-turn+new-session, openapi-fetch typed client. Locked web/e2e/chat.e2e.ts 3/3 GREEN. Verify the data-testid attributes exist, the SSE contract matches (error {code}), types regenerated from the final contract.
- C15 triggers: money/quantity (query_events.cost INTEGER micro-USD D024; eval cost_usd is a REPORTED float metric, not the stored cost — judge separately); Date/time (retention 30-day cutoff, spans created_at UTC); 2+ related writes (trace+spans+query_event per turn — transaction/named recovery); fetch/HTTP timeout+abort (judge backoff, chat); unbounded cache (eval details, span buffer) limit; await in loop (eval concurrency 4 — named reason); JSON.parse (judge response, SSE) validation.
- C16 Invariants: I2 (no raw question in stdout/logs — tracing CP4-observable), I3/I4 (guardian), I6 (injection/isolation). Verify enforced + failing-when-violated tests. I1/I5 CP2 regression keep green.
- GITLEAKS ALLOWLIST: ebf2d08 adds the CP4 gate log to gitleaks.toml allowlist (public dev test secret, known-debt S1 pattern). Judge S1.
- ANTI-SLOP DEGRADE rows (report-only exit 0): god_function/empty_except-with-justification in pipeline, phantom_import taxdome_qa from eval/ (tool does not see the installed package). Judge each against C3/C4/C6/C13/C15.

Each check = {subject, criterion, requirement, state: evaluated|notRun|notApplicable}. State is mandatory.
A PASS check is one row, no prose. Prose only for findings. Do not stop at the first finding.
Write findings in ASD-STE100 Simplified Technical English: one idea per sentence, 20 words max per instruction, 25 per description, active voice, one term per concept, no hedging. Copy check IDs, states, verdicts, paths, identifiers, numbers verbatim. Do not restate the rubric or the diff.
No command runs longer than 60 s (use `timeout 60`; macOS may need gtimeout). No search outside the repo. Do NOT re-run the full 60-question eval.
Write ONE check table with exactly these columns: | # | Subject | Req | State | Result |
Req = required | optional | required if <condition>, copied from the rubric. NEVER put `notApplicable` in Req — for a non-applicable check Req keeps its rubric value, State=notApplicable, Result=notApplicable. Use ONLY rubric check IDs (C1-C13, C15, C16, S1-S6, T1-T8, W1-W6); do NOT invent rows. Result starts with pass or fail then the finding ID; an optional finding is `fail, F<n>` (Req optional → DEGRADE), never `pass, F<n>`. Every finding sits in its row's Result. No literal pipe characters inside cells.
C15 ENCODING RULE (prior reports were voided for marking C15 `fail` while judging findings DEGRADE-level): C15 is `required if triggered`. A trigger WITHOUT companion AND WITHOUT a one-line named limit = required fail = BLOCK. BUT if the companion is present, OR a one-line named limit explains its absence, OR the approved spec explicitly allows the behavior, the check PASSES — record the reasoning, mark `pass`. Put each finding on the check whose requirement level matches your severity judgment: a defensive gap you judge minor belongs on an OPTIONAL check (C9/C6) as `fail, F<n>` → DEGRADE, NOT on required C15 as BLOCK. Do NOT mark a required check `fail` and claim DEGRADE.
Then a `verdict:` line. EXACT AGGREGATION (apply mechanically after writing rows): (1) ANY required check (Req=required, or required-if-triggered/present and triggered) with Result `fail` OR State `notRun` → BLOCK. (2) else ANY optional check (Req=optional) with Result `fail` → DEGRADE (PASS NOT allowed when any optional finding exists). (3) else → PASS. Your `verdict:` line MUST equal this formula over your own rows. Judge substance independently first, then aggregate mechanically.
Header: reviewed: <diff@commit> | reviewedBy: adversarial (1 fresh context) | decisionLog: <row IDs checked> | window | recheckCondition: diff changed / gates re-run / spec amended.
Write it to the pinned report file changes/build-support-qa-mvp/reviews/adversarial-checkpoint-4.md, then run `agents report`.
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
