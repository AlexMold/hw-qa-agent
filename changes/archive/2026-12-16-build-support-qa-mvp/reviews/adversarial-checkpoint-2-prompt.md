Review only — do not edit files, do not commit, do not run the implementation.
Do not spawn reviewers or subagents of your own; if another pass is needed, recommend it in your report.
Keep every file you write inside the repo, scratch and reports included.
Repo: /workspace/taxdome-help-qa. Checkpoint 2 = tasks 4, 5, 6 of changes/build-support-qa-mvp/tasks.md (change type: API/UI). Diff: git diff 5618eca056ead4df019618a600b08238df4f4da5..HEAD (HEAD=ba57184206533c5da47927a86920ce371a741c77; commits ea29824 sanitizer, 51cb6a0 D1 store, e2c440c retrieval+pipeline, f628012 contracts, fd00876 OpenAI-stream fix, ba57184 gate log+report). Focus line-by-line on backend/src/taxdome_qa/{rag/sanitize.py,rag/pipeline.py,retrieval/hybrid.py,llm/workers_ai.py,store/d1.py,api/__init__.py,ports.py,main.py}, contracts/openapi.json, web/src/api/generated/schema.ts. backend/tests/* are UNLOCKED unit tests (allowed).
Gate log: changes/build-support-qa-mvp/reviews/gates-checkpoint-2.log (gates@fd00876 green: 17/17 CP2 locked + 27/27 serial CP1-2 + 11 gates + anti-slop EXIT=0; red@5618eca precedes, ancestor). GATE_LOG: PASS and LOCK_GATE: PASS (20 locked paths clean against lockCommit 9db50fe) already Coordinator-verified — judge T1 from the log, spend tokens on T2-T8 and the other rubrics.
Read changes/build-support-qa-mvp/proposal.md, tasks.md (tasks 4-6), delta specs/qa-service/spec.md (R4 sessions, R5 pipeline, Invariants I1-I6), living specs/scaffold/spec.md, docs/decision-log.md (active D001-D024) and references/fix.md (rule E) first.
API/UI: read test-lock.json (lockCommit=9db50fe, redCommit=f1559d5), reviews/gates-tests.log, reviews/test-amendments.md (rows 1-2; I1 positive face relocated to test_sessions.py CP2) — T5/T8 judged from them.

You are the adversarial reviewer (1 fresh context). Run EVERY check in all four rubrics below.
Bias: disprove. Start from what the task claims and try to break it; approval is what survives, not the goal.

CP2-SPECIFIC CONTEXT (scrutinize hardest):
- TASK ORDER: task 4 sanitizer must ship BEFORE consumers 5,6 (commit ea29824 precedes 51cb6a0/e2c440c). Verify sanitize() is applied BEFORE any LLM call, before logging, before the retrieval query is built; PIIFilter on log handlers; raw question text never logged (I2). Feedback comment sanitization entry point exists (route wiring is task 11, CP5 — not a CP2 gap).
- ATOMIC CAP INCREMENT (task 5, concurrency invariant): store/d1.py uses ONE `UPDATE ... WHERE turn_count < 50 AND julianday(last_active_at) >= now-7` so a race at turn 49 yields exactly one winner. Verify atomicity (no read-then-write race), distinct 422 codes (session_full/session_expired/invalid_question), idle-7-day expiry, question ≤2000 chars. Agent-scoped GET /api/sessions/{id} cross-agent → 403 (I5). History window last 6 turns trimmed oldest-first to ≤1500 cl100k tokens (tiktoken). Retrieval query = current + previous SANITIZED question.
- PIPELINE (task 6, R5): sanitize→retrieve→cosine abstention gate→answer ≤600 cl100k tokens→SSE sources/token/abstention/error/done. top_cosine = whole-index max (absolute relevance, NOT RRF rank). Primary chat failure BEFORE first token → fallback ONCE (glm-4.7-flash); fallback fails OR primary fails AFTER streaming started → SSE error, NO partial Turn. Post-done D1 store failure → answer delivered, stdout JSON trace authoritative, post-done error event, best-effort retry. Verify these branches against the locked tests + code; the abstention threshold is CONFIGURED (calibration on a labelled split separate from gold is eval task 10, CP4 — not a CP2 gap, but check the gate logic is real, not a stub).
- I1 (agentId only from verified claims): now CP2-observable — chat route ignores client-supplied agent_id, scope = JWT agentId; test_i1_agentid_only_from_verified_claims (relocated to test_sessions.py) posts chat with agent_id=mallory + valid token, asserts session agent_id=ann. Verify enforced + covered.
- LIVE SMOKE honesty: Implementer claims real Workers AI REST via env token (bge-m3 1024d, gemma-4-26b-a4b-it + glm-4.7-flash chat "OK"), and fixed fd00876 to parse OpenAI-compatible stream chunks (choices[].delta.content) alongside the mock's {response} format; reasoning_content excluded from the answer. The locked tests use MockWorkersAI (tests/harness.py) + real local SQLite — GREEN offline. You MAY re-verify a live sample via env CF_API_TOKEN/CLOUDFLARE_API_TOKEN + CF_ACCOUNT_ID/CLOUDFLARE_ACCOUNT_ID (account 24c0c5d2ecde8cde81184fb7c97bc42a), REST https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/ai/run/<model>. CHILD-ENV POLICY (binding): wrangler config and credential stores are BLOCKED from you by policy — do NOT read them, do NOT use wrangler whoami/OAuth; env token ONLY. Deploy impossible with this token by design. If env token absent/lacks scope, record the live re-verify as notRun and judge from the committed code + locked tests; do NOT fabricate.
- GITLEAKS ALLOWLIST: f628012 adds the CP2 gate log to gitleaks.toml allowlist (test JWTs signed with the committed PUBLIC test secret, same pattern as CP1). This is the known-debt S1 (scaffold-cp1) pattern — judge whether it is a real secret leak (S1) or a justified test-secret allowlist; the test secret is public/dev-only (dev-backend-test-secret-…), not a production credential.
- C15 triggers to check: fetch/HTTP (Workers AI REST, D1 REST) needs timeout+abort; money/quantity (cost micro-USD INTEGER per D024) never float; Date/time (JWT exp/iat, idle-7-day julianday, created_at) explicit UTC; 2+ related writes (atomic turn increment, session+turn creation, post-done trace/event writes) transaction/idempotence/named recovery; unbounded cache (history window, login_attempts) eviction/limit; JSON.parse/external payload (Workers AI response, SSE chunks, D1 rows) schema validation/real error handling; await in loop over independent items (streaming chunks) named reason for serial.
- C16 Invariants I1-I6: judge which are CP2-observable (I1 agentId scope, I2 PII never raw-logged, I3 abstention/no-fabrication, I5 agent-scoped 403) and whether each is enforced (type/DB constraint/guard) + covered by a failing-when-violated test. I4/I6 if CP2-observable.
- ANTI-SLOP DEGRADE rows (report-only, exit 0): judge each against C3/C4/C6/C13/C15 — optional findings = DEGRADE, required violations = BLOCK.

Each check = {subject, criterion, requirement, state: evaluated|notRun|notApplicable}. State is mandatory.
A PASS check is one row, no prose. Prose only for findings. Do not stop at the first finding.
Write findings in ASD-STE100 Simplified Technical English: one idea per sentence, 20 words max per instruction, 25 per description, active voice, one term per concept, no hedging. Copy check IDs, states, verdicts, paths, identifiers, numbers verbatim. Do not restate the rubric or the diff.
No command runs longer than 60 s (use `timeout 60`; macOS may need gtimeout). No search outside the repo.
Write ONE check table with exactly these columns: | # | Subject | Req | State | Result |
Req = required | optional | required if <condition>, copied from the rubric. NEVER put `notApplicable` in the Req column — for a check that does not apply, Req keeps its rubric value (required/optional), State=notApplicable, Result=notApplicable. State = evaluated | notRun | notApplicable. Result starts with pass or fail, then the finding ID; an optional finding is `fail, F<n>` (Req optional makes it DEGRADE), never `pass, F<n>`. Every finding, optional ones included, sits in its row's Result. No literal pipe characters inside cells.
Then a `verdict:` line. EXACT VERDICT AGGREGATION (apply mechanically after writing rows; prior CP1 reports were voided for mismatch): (1) if ANY required check (Req=required, or required-if-triggered/present and triggered) has Result starting `fail` OR State=`notRun` → verdict: BLOCK. (2) else if ANY optional check (Req=optional) has Result starting `fail` → verdict: DEGRADE (PASS is NOT allowed when any optional finding exists). (3) else → verdict: PASS. Your `verdict:` line MUST equal this formula over your own rows. Judge substance independently first, then aggregate mechanically.
Header: reviewed: <diff@commit> | reviewedBy: adversarial (1 fresh context) | decisionLog: <row IDs checked> | window | recheckCondition: diff changed / gates re-run / spec amended.
Write it to the pinned report file changes/build-support-qa-mvp/reviews/adversarial-checkpoint-2.md, then run `agents report`.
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

C15 ENCODING RULE (a prior report was voided for marking C15 `fail` while judging the findings DEGRADE-level — apply the rubric precisely): C15 is `required if triggered`. A trigger WITHOUT its companion AND WITHOUT a one-line named limit = required fail = BLOCK. BUT if the companion is present, OR a one-line named limit explains its absence, OR the approved spec explicitly allows the behavior, the check PASSES — record that reasoning in the Result and mark `pass`. Examples to judge on substance: (a) money/quantity — D024 requires the STORED cost to be INTEGER micro-USD; if the column is INTEGER and a named limit bounds any float-intermediate drift (e.g. free-tier chat $0 within allocation), that is a named limit → pass or optional, NOT a required fail. (b) 2+ related writes — if the spec explicitly allows best-effort post-done store failure (R5.S6: answer delivered, stdout authoritative, post-done error event), the named recovery IS the companion → pass. (c) JSON.parse/external payload — judge whether real error handling (status/success checks + propagation) is present; a defensive gap you judge minor belongs on an OPTIONAL check (e.g. C9/C6) as `fail, F<n>` → DEGRADE, not on required C15 as a BLOCK. Put each finding on the check whose requirement level matches your severity judgment. Do NOT mark a required check `fail` and claim DEGRADE.
TABLE FORMAT: use ONLY the rubric check IDs (C1-C13, C15, C16, S1-S6, T1-T8, W1-W6). Do NOT invent rows (e.g. C14 is not in the rubric). The Req column must be exactly `required`, `optional`, or `required if <condition>` — NEVER `notApplicable` (that goes in State). For a non-applicable check: Req keeps its rubric value, State=notApplicable, Result=notApplicable.
