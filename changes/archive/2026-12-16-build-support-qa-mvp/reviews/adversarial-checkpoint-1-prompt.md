Review only — do not edit files, do not commit, do not run the implementation.
Do not spawn reviewers or subagents of your own; if another pass is needed, recommend it in your report.
Keep every file you write inside the repo, scratch and reports included.
Repo: /workspace/taxdome-help-qa. Checkpoint 1 = tasks 1, 2, 3 of changes/build-support-qa-mvp/tasks.md (change type: API/UI). Diff: git diff b9dff6bec9f237a97eb2cecf4a166744bd99e753..HEAD (HEAD=bcaa87b; implementation commits 211c8cb auth, fd0d5b0 ingest+corpus, 9f0ea2b nightly CI, f98acb7 evidence, 9b70140 gate log+report, bcaa87b log T8 correction+prompts). NOTE: corpus/ is the committed 694-page markdown snapshot + index artifacts (DATA, not hand-written code) — focus your line-by-line reading on ingest/, backend/src/taxdome_qa/, scripts/, contracts/, .github/workflows/nightly.yml, docs/evidence/, web/src/api/generated/.
Gate log: changes/build-support-qa-mvp/reviews/gates-checkpoint-1.log (gates@9b70140 green, red@7d740e3 precedes; later commit bcaa87b touches only changes/). GATE_LOG: PASS and LOCK_GATE: PASS (20 locked paths clean against lockCommit 1688376) already verified by the Coordinator — judge T1 from the log, spend tokens on T2-T8 and the other rubrics.
Read changes/build-support-qa-mvp/proposal.md, tasks.md (tasks 1-3), delta specs/corpus + specs/qa-service, the living specs/scaffold/spec.md, docs/decision-log.md (active rows D001-D024) and references/fix.md (rule E) first.
API/UI: read changes/build-support-qa-mvp/test-lock.json (lockCommit=1688376, redCommit=7d740e3), reviews/gates-tests.log (red@7d740e3), reviews/test-amendments.md (rows 1-2) — T5 and T8 are judged from them.

You are the adversarial reviewer (1 fresh context). Run EVERY check in all four rubrics below.
Bias: disprove. Start from what the task claims and try to break it; approval is what survives, not the goal.

CP1-SPECIFIC CONTEXT (scrutinize these claims hardest):
- USER RULINGS (binding): auth is STATELESS HS256 per D014 — NO issued-token registry/allowlist/revocation (a prior Implementer added one + an unauthorized D025 decision-log row; BOTH were removed this run). Verify no registry remains (grep register_issued_token/token_was_issued/issued_tokens) and docs/decision-log.md has D001-D024 only (no D025). A payload re-signed with the correct secret IS valid (correct stateless behavior).
- AMENDMENTS (test-amendments.md): #1 test_i1_agentid_only_from_verified_claims relocated test_auth.py(CP1)→test_sessions.py(CP2) (arbiter PASS, it needs chat+sessions = CP2). #2 R3.S2 "tampered" variant changed to modified payload keeping the ORIGINAL signature (no re-sign) — user-approved; stateless HS256 rejects it via signature mismatch. Verify these are the ONLY locked-test changes and each has an amendment row; lockedFiles otherwise unchanged since lockCommit 1688376 (T5).
- R1.S2 live-crawl evidence (docs/evidence/live-crawl.json): claims ok=16/16, docker=true, headed Chromium in Docker passed the Cloudflare bot check from a residential IP. Verify pages[].path point at committed corpus markdown with frontmatter (--- url: ---). Verify the crawl invocation is fixed: ingest/run_live_docker.sh uses `docker run --init` AND `sh -c "timeout 300 xvfb-run -a python …"` (xvfb-run as PID1 without --init hangs — never execs python).
- R1.S3 challenge-fallback evidence (docs/evidence/live-challenge.json): HONESTY CAVEAT — the real site was NOT challenged today (ok=16 headless+headed), so this evidence uses a CONTROLLED LOCAL FIXTURE (challenge_source=controlled-local-fixture), exit_code=1 observed from run_live return code (not hardcoded). Scrutinize: does the fixture genuinely exercise the real challenge-detection + refusal + snapshot-untouched + CI-fallback code path end to end, or is it a fake pass? snapshot_sha_before==after, ci_fallback=snapshot, alert=true, nightly.yml contains source=snapshot. This is the A-11 headless-reproducibility gap; judge whether the fixture is legitimate evidence or a stub passed off as real (C13).
- EMBEDDINGS: claims corpus/embeddings.npy = REAL bge-m3 (2353,1024) float32, cosine 0.999998 vs live Workers AI REST. You MAY re-verify a sample via the env Workers-AI-only token: CF_API_TOKEN / CLOUDFLARE_API_TOKEN + CF_ACCOUNT_ID / CLOUDFLARE_ACCOUNT_ID (account 24c0c5d2ecde8cde81184fb7c97bc42a), REST https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/ai/run/@cf/baai/bge-m3. CHILD-ENV POLICY (binding): the wrangler config and other credential stores are BLOCKED from you by policy — do NOT read them; use ONLY the env token. Deploy with this token is impossible by design (Workers AI scope only). If the env token is absent/lacks scope, record T2/C2 as notRun for the live re-verify and judge from the committed cache shape + the Implementer's recorded cosine, do NOT fabricate.
- ANTI-SLOP DEGRADE rows (report-only, exit 0): god_function chunk_page/crawl_pages, phantom_import crawl_pages (lazy playwright import), interface_only_class record_challenge.Handler, undeclared_dependency ingest modules, lint_escape require_agent, empty_except test_verify_rejects_alg_none. Judge each against C3/C4/C6/C13/C15 — optional findings = DEGRADE, required violations = BLOCK.
- C15 triggers to check: fetch/HTTP (Workers AI REST, crawl) needs timeout+abort; money/quantity (cost micro-USD INTEGER per D024) never float; Date/time (JWT exp/iat, nightly cron, retention) explicit UTC; 2+ related writes (blue/green index swap, D1) transaction/idempotence; unbounded cache (embeddings cache, rate-limit map) eviction/limit; JSON.parse/external payload (crawl frontmatter, Workers AI response) schema validation.
- C16 Invariants: the change delta Invariants I1-I6 — I1 (agentId only from verified claims) positive face now CP2; the 401 faces stay CP1. Judge which invariants are CP1-observable and whether each is enforced + covered by a failing-when-violated test.

Each check = {subject, criterion, requirement, state: evaluated|notRun|notApplicable}. State is mandatory.
required + (failed or notRun) = BLOCK. optional finding = DEGRADE. notApplicable stays as a row.
A PASS check is one row, no prose. Prose only for findings. Do not stop at the first finding.
Write findings in ASD-STE100 Simplified Technical English: one idea per sentence, 20 words max per instruction, 25 per description, active voice, one term per concept, no hedging. Copy check IDs, states, verdicts, paths, identifiers, numbers verbatim. Do not restate the rubric or the diff.
No command runs longer than 60 s (use `timeout 60`; macOS may need gtimeout). No search outside the repo. The brief/corpus excerpt you need is in the repo — ask for a copy instead of reading a path outside it.
Write ONE check table with exactly these columns: | # | Subject | Req | State | Result |
Req = required | optional | required if <condition>, copied from the rubric. State = evaluated | notRun | notApplicable. Result starts with pass or fail, then the finding ID; an optional finding is `fail, F<n>` (Req optional makes it DEGRADE), never `pass, F<n>`. Every finding, optional ones included, sits in its row's Result. No literal pipe characters inside cells.
Then a `verdict: PASS|DEGRADE|BLOCK` line; the Coordinator recomputes it from the rows with scripts/review-verdict.mjs and a mismatch voids the report. Add the decision-log row IDs you checked (header decisionLog:). Header: reviewed: <diff@commit> | reviewedBy: adversarial (1 fresh context) | decisionLog: <row IDs> | window | recheckCondition: diff changed / gates re-run / spec amended.
Write it to the pinned report file changes/build-support-qa-mvp/reviews/adversarial-checkpoint-1.md, then run `agents report`.
The report file is the truth; the nudge only wakes the parent.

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

VERDICT MECHANICS (a prior report was voided for VERDICT_MISMATCH — avoid repeating): your claimed `verdict:` line MUST equal what the rows compute. A REQUIRED check (Req=required, or required-if-triggered and triggered) with a `fail` result = BLOCK. Only OPTIONAL findings (Req=optional) = DEGRADE. Do NOT write `fail` on a required check and then claim DEGRADE. If you judge a finding to be DEGRADE-level, either it sits on an optional check, or the required check PASSES because its companion/named-limit is present (C15) or the failure path is acceptably handled with a one-line comment (C4) — record that reasoning in the row and mark it pass. If a required check genuinely fails, claim BLOCK. Run every check; judge substance independently.

EXACT VERDICT AGGREGATION (two prior reports were voided for VERDICT_MISMATCH — apply this formula mechanically after writing your rows):
1. If ANY required check (Req=required, or required-if-triggered/present and triggered) has Result starting `fail` OR State=`notRun` → verdict: BLOCK.
2. Else if ANY optional check (Req=optional) has Result starting `fail` (an optional finding) → verdict: DEGRADE. (PASS is NOT allowed when any optional finding exists.)
3. Else (every required pass, zero optional findings) → verdict: PASS.
Your `verdict:` line MUST equal this formula's output over your own rows. Judge each check's substance independently first; then aggregate mechanically. If you write `fail, F<n>` on an optional row, the verdict is DEGRADE, not PASS.
