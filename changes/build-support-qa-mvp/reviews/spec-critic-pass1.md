# Spec critic pass 1 — build-support-qa-mvp

change: build-support-qa-mvp | pass: 1 | reviewer: spec-critic (fresh context) | date: 2026-12-15
scope: proposal.md, tasks.md, 5 delta specs, decisions in force, scaffold contract (referenced by Context/D018)
aggregate: **BLOCK** — 9 BLOCK findings, 16 DEGRADE findings.
Stop: one pass. A recheck names only the failing IDs given.

## Checks A1–A8

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | all tasks | evaluated | BLOCK — F6, F16, F25: judge undefined, no NFR measurement method, placeholder verify URL |
| A2 | dependency order | all tasks | evaluated | BLOCK — F4, F7, F8: listed Depends are backward, but deploy env, calibration data and contract refresh are forward semantic deps |
| A3 | Testing Strategy gap | all tasks | evaluated | DEGRADE — F10, F16: every task has a test plan; D1 test target and NFR measurement methods are unnamed |
| A4 | vague acceptance | R1, R6, R9, R11 | evaluated | BLOCK — F6, F11, F25: judge/precision undefined, bucket burst unnamed, page proxy and manifest wording loose |
| A5 | decision conflict | D008, D012, D015 | evaluated | DEGRADE — no active conflict; D012 amended by D013 (named); D008 rationale cites superseded D004 pricing (F25) |
| A6 | scope leak | all tasks | evaluated | DEGRADE — F18: all tasks Req-tagged, no non-goal drift; task 1 input source is unnamed |
| A7 | refusal space | R1, R2, R5 | evaluated | BLOCK — F7, F12, F20: tasks 1 and 6 name classes + differential tests; task 5 gate and task 6 URL matcher do not; task 2 loss limit unrecorded |
| A8 | invariant gap | qa-service Invariants | evaluated | BLOCK — F2, F14: all 4 invariants name a guard + failing test; invariant 2 contradicts agentId stdout, comment scope open |

## Spec-hole classes

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| SH1 | missing requirement | R3, R4, R5, R7 | evaluated | found — F10, F13, F14, F15: env contract, error paths, comment scope, session read scope |
| SH2 | ambiguous SHALL | R1, R5, R6, R9 | evaluated | found — F6, F7, F11, F21: precision denominator, score basis, burst capacity, expected page count |
| SH3 | untestable scenario | R2.S2, R6.S2, R7.S3, R9.S2 | evaluated | found — F1, F6, F16: spans retention, judge gate, cold-start and CI timing methods |
| SH4 | missing unhappy path | R3, R4, R5, R7 | evaluated | found — F13: upstream failure, store failure, input bounds, cap race, login abuse |
| SH5 | storage without Data design | D1 tables | evaluated | found — Data design exists; F1 spans.created_at missing, F9 migration ownership, FK/indexes unnamed |
| SH6 | contract gap between tasks | 2↔11, 3↔scaffold, 5↔9, 8↔11 | evaluated | found — F5, F8, F9, F10, F19, F24: SSE schema, OpenAPI refresh, stub routes, cron handlers, check-docs.sh |
| SH7 | invariant without guard or failing test | qa-service Invariants | evaluated | found — guards and tests present; F2 internal conflict, F14 scope gap |
| SH8 | task drifting into a non-goal | all tasks | evaluated | not found — analytics CLI-only, assistant-ui defaults, one-pass pipeline, no SSO, no dashboard |

## Findings

### F1 evaluated BLOCK
The spans table has no created_at column. The retention cron cannot select old spans.
Where: changes/build-support-qa-mvp/proposal.md:44; specs/qa-service/spec.md:80.
Condition: the nightly DELETE WHERE created_at < now-30d runs on spans.
Fix: add created_at to spans in Data design before scaffold writes 0001_init.sql. Name foreign keys and retention indexes.

### F2 evaluated BLOCK
Invariant 2 forbids PII in stdout. R7.S1 writes agentId to stdout, and D014 sets agentId to a self-declared name.
Where: specs/qa-service/spec.md:84,72; docs/decision-log.md:18.
Condition: the trace JSON line carries agentId="ann"; the log filter treats names as PII.
Fix: exempt the pseudonymous agentId in invariant 2, or store a hashed agentId.

### F3 evaluated BLOCK
R4.S3 requires UI behavior. Task 4 owns R4.S3, and checkpoint 4-6 locks it before task 9 builds the UI.
Where: specs/qa-service/spec.md:31; tasks.md:24,66.
Condition: the locked R4.S3 test asserts "the UI starts a new session" at checkpoint 4-6.
Fix: move the UI clause to R8, or lock R4.S3 at checkpoint 7-9.

### F4 evaluated BLOCK
R2.S2 and R6.S2 need Cloudflare deploy, cron and sleep. Deploy lands in task 11, after checkpoints 1-3 and 7-9 lock them.
Where: tasks.md:15,38,54,63,69; specs/corpus/spec.md:25-27; specs/qa-service/spec.md:63-65.
Condition: checkpoint 1-3 locks R2.S2 GREEN; the nightly job calls wrangler deploy before any deploy config exists.
Fix: lock config and local checks early; lock CF-observed R2.S2 and R6.S2 at checkpoint 10-12.

### F5 evaluated BLOCK
Tasks 5 and 9 share no SSE contract. Event names, payloads, abstention and error sequence, and the question route are unnamed.
Where: proposal.md:39-41; specs/qa-service/spec.md:38,42; specs/web-ui/spec.md:8; tasks.md:28,46.
Condition: sources streams retrieved URLs before the gate; the Guardian can abstain after sources already streamed.
Fix: add an SSE event schema and the question route contract before /tests. Enumerate public routes (/health, login, static).

### F6 evaluated BLOCK
R9.S2 gates exit 0 on the acceptable rate. The judge model, prompt and precision denominator are unnamed; A-02 adds a human spot check.
Where: specs/eval/spec.md:12; assumptions.md:9; question-pool.md:9.
Condition: the runner cannot compute "acceptable" without a fixed judge; Q2 scopes precision to the 50 in-corpus questions.
Fix: define acceptable via a fixed named judge; scope precision to 50 in-corpus; gate advisory coverage. Keep the human spot check outside the exit code.

### F7 evaluated BLOCK
Task 5 calibrates the abstention threshold on a validation split. No labelled set exists before task 10, and the score basis is unnamed.
Where: tasks.md:28; specs/qa-service/spec.md:41.
Condition: RRF scores are rank-based; an absolute threshold on RRF is not a relevance measure. Calibrating on the gold out-set fits the gate to the test.
Fix: add a labelled calibration set separate from gold at task 5; name the cosine basis and the A7 limit class.

### F8 evaluated BLOCK
No build task re-dumps contracts/openapi.json. The scaffold drift gate fails after tasks 3, 4 and 8 change routes.
Where: changes/scaffold-support-qa/tasks.md:16-17; tasks.md:19,24,42,46,63.
Condition: checkpoint 1-3 requires gates green; the committed snapshot still describes the 501 stub.
Fix: name the contract re-dump step in the last route task (8); regenerate frontend types after it.

### F9 evaluated DEGRADE
Scaffold task 3 and build task 11 both own deploy/migrations/0001_init.sql. Editing an applied migration breaks redeploy idempotency.
Where: changes/scaffold-support-qa/tasks.md:16; tasks.md:54.
Condition: a schema fix (F1) lands in 0001 after the first apply.
Fix: scaffold owns 0001; build adds 0002+; remove 0001 from task 11 Files.

### F10 evaluated BLOCK
The D1 integration target and the runtime env contract are unnamed. /tests must lock D1 tests before build.
Where: tasks.md:24,42,50,54.
Condition: the adapter uses D1 REST; local runs and eval --local need a target and credentials.
Fix: name the D1 test target and the env list (JWT_SECRET, DEMO_PASSWORD, CF token, D1 id, CHAT_MODEL).

### F11 evaluated DEGRADE
The token bucket names 2 rps but no burst capacity or scope. 20 stable streams need a defined admission ramp.
Where: specs/qa-service/spec.md:60-61; tasks.md:37,75.
Condition: a bucket with burst 1 rejects 23 of 25 simultaneous connections; the 20-stream check never holds 20 streams.
Fix: name burst capacity and global scope; ramp k6 at ≤2 rps to hold 20 streams.

### F12 evaluated DEGRADE
The Guardian matches citation URLs by membership. Normalization rules are unnamed, so URL variants strip valid citations or pass hallucinations.
Where: tasks.md:31-33; specs/qa-service/spec.md:85.
Condition: the model emits a trailing slash, fragment or case variant of a retrieved URL. A7 normalizer class applies.
Fix: name URL canonicalization rules and add a differential test over URL variants.

### F13 evaluated DEGRADE
No scenario covers upstream failure, store failure, bad input or the cap race.
Where: specs/qa-service/spec.md:33-80 (R3, R4, R5, R7).
Condition: Workers AI 5xx mid-stream; D1 REST down; empty or oversized question; two posts at turn 20; login brute force.
Fix: add error scenarios (SSE error event, trace outcome, 422 bounds) and an atomic cap increment. Rate-limit login.

### F14 evaluated DEGRADE
Feedback comments store raw free text. Invariant 2 covers turns and stdout only, so PII in comments is unguarded.
Where: specs/qa-service/spec.md:75-76,84.
Condition: an agent pastes client names or the raw question into the comment field.
Fix: sanitize comments before storage and logging, or record a named limit.

### F15 evaluated DEGRADE
GET /api/sessions/{id} has no stated agent scope. D014 says attribution, not authz; cross-agent reads are undecided.
Where: specs/qa-service/spec.md:23; docs/decision-log.md:18.
Condition: agent B requests the session id of agent A.
Fix: state whether session reads are agent-scoped or open to all Support agents.

### F16 evaluated DEGRADE
R6.S2 cold start and R2.S2 CI time have no measurement method. R5.S5 does not name the target environment.
Where: specs/qa-service/spec.md:52-54,63-65; specs/corpus/spec.md:25-27; tasks.md:15,38.
Condition: the verify commands (pytest, grep, k6) do not observe a CF cold start or a 15-min CI run.
Fix: name the procedure and target for each NFR measurement (cold start, CI duration, k6 environment).

### F17 evaluated DEGRADE
D015 leaves the final model to eval. Task 5 needs a default model, and R9.S3 names no switch mechanism.
Where: docs/decision-log.md:19; tasks.md:28,50; specs/eval/spec.md:14-16.
Condition: the runner cannot switch a server-side model without a named env path and restart or redeploy.
Fix: name a default CHAT_MODEL and the switch path (env restart local, redeploy deployed).

### F18 evaluated DEGRADE
Task 1 ports an ingestion script with no named in-repo source. The corpus sits in a local archive outside the repo.
Where: tasks.md:8; proposal.md:27.
Condition: .context/ content must never enter tracked files; the implementer needs a legal source path.
Fix: name the script and corpus source path and the rewrite-or-commit path into the repo.

### F19 evaluated DEGRADE
Task 3 expects a scaffold 501 login stub. The scaffold spec names only POST /api/chat as the example product route.
Where: tasks.md:20; changes/scaffold-support-qa/specs/scaffold/spec.md:10-12.
Condition: the stub app omits /api/auth/login; the RED fails on a 404, not on the stated 501 premise.
Fix: enumerate stub routes (login, chat, sessions, feedback) in the scaffold spec.

### F20 evaluated DEGRADE
The anomaly guard accepts up to 10% article loss. This silent-loss limit is not recorded as an A7 named limit.
Where: specs/corpus/spec.md:21-23; tasks.md:14.
Condition: a rebuild drops 9% of articles; the swap passes and the loss is silent.
Fix: record the ≤10% silent-loss limit on task 2 and in docs/known-limits.md.

### F21 evaluated DEGRADE (guess R1.S3 — user decision)
A reasonable user can choose exit 0 with a warning over a non-zero exit. Non-zero fails the nightly job on every challenge.
Where: specs/corpus/spec.md:14-16.
Condition: the live crawl hits a challenge (A-11: headless path unverified); the expected page count has no named source.
Fix: user confirms the exit code; name the expected-count source (previous manifest).

### F22 evaluated DEGRADE (guess R4.S2 — user decision)
A reasonable user can choose current-question-only or an LLM rewrite. Concatenation dilutes the embedding and doubles BM25 noise.
Where: specs/qa-service/spec.md:25-27.
Condition: the 1500-token cap names no tokenizer; the previous question must be the sanitized text.
Fix: user confirms the query strategy; name the tokenizer and use the sanitized previous question.

### F23 evaluated DEGRADE (guess R4.S3 — user decision)
A reasonable user can set other caps (for example 50 turns, 7-day TTL). 422 also conflates expired and full.
Where: specs/qa-service/spec.md:29-31.
Condition: an idle session returns the same error code as a full session; the UI cannot distinguish them.
Fix: user confirms caps; split error codes or state the single-code decision.

### F24 evaluated DEGRADE (mechanical)
Verify commands name files that no Files list owns.
Where: tasks.md:28 (test_retrieval.py), 32 (test_guardian.py), 42 (test_feedback.py), 59 (scripts/check-docs.sh), 38/42/54 (Worker cron handler files), 46 (web unit tests for vitest).
Fix: add each missing file to its owning task's Files list.

### F25 evaluated DEGRADE (mechanical)
Wording and verify items weaken objective checks.
Where and fix, one line each:
- tasks.md:54: `<public-url>` placeholder is not runnable; resolve the URL from wrangler output.
- tasks.md:15: grep 'cron' matches any cron; match the `0 3 * * *` schedule.
- tasks.md:50: `&& echo exit=$?` always prints 0; rely on the runner exit code.
- specs/corpus/spec.md:8: "matches the manifest" is circular; write "matches the committed manifest".
- specs/platform/spec.md:23: "≤3 pages" has no proxy; name a word count or rendered PDF limit.
- proposal.md:50-51: "(guess, confirmed at gate)" reads as confirmed; write "to confirm at gate".
- docs/decision-log.md:12: D008 rationale cites superseded D004 pricing; cost_estimate.py must use D015 pricing, including the fallback model.
- tasks.md:28: "top 5–6" names no selection rule; fix the count or the rule.

## Confirmed without finding

- All 11 requirements R1–R11 trace to tasks; every scenario appears in a task Acceptance and a Checkpoint lock set.
- All listed Depends point backward; checkpoints cover every task in groups of 3.
- Tasks 1 and 6 carry A7 named limit classes plus differential tests against ground truth outside the guard's own model.
- All 4 invariants name a guard and a failing test in the Testing Strategy (conflicts F2/F14 are semantic, not missing guards).
- No task drifts into a non-goal; no active decision is contradicted.
