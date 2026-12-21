Review only — do not edit files, do not commit, do not run the implementation.
Do not spawn reviewers or subagents of your own; if another pass is needed, recommend it in your report.
Keep every file you write inside the repo, scratch and reports included: a path outside it stalls on a human approval.
Repo: /workspace/taxdome-help-qa. Checkpoint 1 = tasks 1, 2, 3 of changes/scaffold-support-qa/tasks.md (change type: non-API/UI, lite track). Diff: `git diff 06ce925..1fee793` (scaffold source commits dc727f0, 78ec128, 66eabce, 1fee793; later commits touch only changes/ evidence).
Gate log: changes/scaffold-support-qa/reviews/gates-checkpoint-1.log (last entry gates@66eabce, GATE_LOG: PASS). Judge T1 from the log; spend tokens on T2-T7 and the other rubrics, not on re-running gates. If you must re-run a gate, run it SOLO and paste the command + output + EXIT into your report file.
Read changes/scaffold-support-qa/proposal.md, tasks.md, specs/scaffold/spec.md, docs/decision-log.md (active rows D001-D023) and AGENTS.md first. This is a non-API/UI change: no test-lock.json, no locked files.
You are the adversarial reviewer (1 fresh context). Run EVERY check in the rubric below (all four persona tables C/S/T/W).
Bias: disprove. Start from what the task claims and try to break it; approval is what survives, not the goal.
Each check = {subject, criterion, requirement, state: evaluated|notRun|notApplicable}. State is mandatory.
required + (failed or notRun) = BLOCK. optional finding = DEGRADE. notApplicable stays as a row.
A PASS check is one row, no prose. Prose only for findings. Do not stop at the first finding.
Write findings in ASD-STE100 Simplified Technical English: one idea per sentence, 20 words max per instruction and 25 per description, active voice, one term per concept, no hedging. Copy check IDs, states, verdicts, paths, identifiers and numbers verbatim. Do not restate the rubric or the diff.
No command runs longer than 60 s (`timeout 60` or `gtimeout 60` if available). No search outside the repo. The brief or corpus excerpt you need is in the repo — ask for a copy instead of reading a path outside it.
Write ONE check table with exactly these columns: | # | Subject | Req | State | Result |
Req = required | optional | required if <condition>, copied from the rubric. State = evaluated | notRun | notApplicable. Result starts with pass or fail, then the finding ID. Every finding, optional ones included, sits in its row's Result.
Then a `verdict: PASS|DEGRADE|BLOCK` line; the Coordinator recomputes it from the rows with scripts/review-verdict.mjs and a mismatch voids the report. Add the decision-log row IDs you checked. Header: reviewedBy: adversarial (1 fresh context), reviewed: 06ce925..1fee793, decisionLog, window, recheckCondition.
Write it to the pinned report file changes/scaffold-support-qa/reviews/adversarial-checkpoint-1-cycle2.md, then run `agents report`. The report file is the truth; the nudge only wakes the parent.

Specific things to disprove for this scaffold:
- R1.S2: do all four product routes (login, chat, sessions/{id}, feedback) return 501 (not 404) AND does contracts/openapi.json declare them with request/response models? A snapshot with /health alone fails.
- R3.S2: does the drift gate catch BOTH a stale openapi.json AND a stale generated schema.ts?
- R4.S1: does import-linter judge real stub modules (api/rag/retrieval/llm/store), not a vacuous contract?
- R2.S1/S2: does gates.sh actually run all 11 gates + a negative smoke per gate (inject→exit1→revert) + the <60s timing assertion? Does CI run gates.sh?
- D1 schema (0001_init.sql): six tables with created_at, PK/FK, indexes per the proposal Data design (spans.created_at present for retention)?
- .context hygiene: no .context content in any tracked file or commit.
- No product behavior leaked in (no RAG/auth logic/real ingestion/eval/chat UI — those are the MVP change).
--- RUBRIC (all four persona tables) ---
### Persona 1 — code-reviewer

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

--- GATE LOG TAIL ---
== gate: hadolint ==
negative smoke ok: ruff (exit 1)
negative smoke ok: mypy (exit 1)
negative smoke ok: pytest (exit 1)
negative smoke ok: import-linter (exit 1)
negative smoke ok: eslint (exit 1)
negative smoke ok: tsc (exit 2)
negative smoke ok: vitest (exit 1)
negative smoke ok: dependency-cruiser (exit 2)
negative smoke ok: openapi-drift (exit 1)
negative smoke ok: openapi-drift (exit 1)
negative smoke ok: gitleaks (exit 1)
negative smoke ok: hadolint (exit 1)
gate suite ok: 11 gates + negative smokes in 7s (<60s)
EXIT=0

$ bash scripts/check-openapi-drift.sh; echo EXIT=0
openapi drift ok: snapshot and schema.ts match
EXIT=0
```
