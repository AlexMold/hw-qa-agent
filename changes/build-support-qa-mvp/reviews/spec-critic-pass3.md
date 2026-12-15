# Spec critic pass 3 (recheck) — build-support-qa-mvp

change: build-support-qa-mvp | pass: 3 (recheck, revision 4) | reviewer: spec-critic (fresh context) | date: 2026-12-15
scope: ONLY the revision-4 surface — R5.S6 (runtime fallback), R12.S1–S3, invariant 6, the judge change to glm-5.3 (R9.S2), and the 13-task/5-checkpoint restructure (dependency order, scenario→task coverage, checkpoint lock sets). Settled pass-1/2 fixes verified for regression. Settled findings are not re-reported.
aggregate: **BLOCK** — 5 BLOCK findings (F26–F30), 9 DEGRADE findings (F31–F39).
Stop: one pass. A recheck names only the failing IDs given.
Evidence paths are relative to the repo root. `spec.md` lines refer to `changes/build-support-qa-mvp/specs/<capability>/spec.md`; `tasks.md` and `proposal.md` refer to `changes/build-support-qa-mvp/`.

## Checks A1–A8

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | tasks 7, 8, 11, 12; R12.S3 | evaluated | BLOCK — F30: spend projection has no rule and no source; F33: token cap has no check; F38: stale self-checks |
| A2 | dependency order | tasks 4–6; CP3 lock set | evaluated | BLOCK — F28: sanitizer ships after its consumers; F29: R5.S5 locks before deploy |
| A3 | Testing Strategy gap | new resilience surface | evaluated | DEGRADE — F33: token cap absent; breaker, injection, spend-cap and fallback tests present (tasks.md:86) |
| A4 | vague acceptance | R5.S6, R12.S1–S3 | evaluated | BLOCK — F26, F27: fallback and store-failure sequences undefined; F30: projection undefined; F31: trip rule underspecified |
| A5 | decision conflict | D019, D015 | evaluated | DEGRADE — F30: D019 says daily cap, R12.S3 says monthly projection; F36: nemotron unlogged |
| A6 | scope leak | tasks 7, 11, 12 | evaluated | not found — one pass kept; fallback is one retry, not a loop; judge is eval-only; no non-goal drift |
| A7 | refusal space | R12.S2, task 7 | evaluated | DEGRADE — F35: injection guard names no limit class and no probe corpus; tasks 1, 2, 5, 6 keep theirs |
| A8 | invariant gap | invariant 6 | evaluated | DEGRADE — F35: guard and test exist; the wording conflicts with the R4.S2 history window |

## Spec-hole classes

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| SH1 | missing requirement | R12 | evaluated | found — F33: the 600-token output cap has no scenario |
| SH2 | ambiguous SHALL | R5.S6, R12.S1, R12.S3 | evaluated | found — F26, F30, F31 |
| SH3 | untestable scenario | R5.S6, R5.S5@CP3, R12.S3, R2.S2@CP5 | evaluated | found — F27, F29, F30, F39 |
| SH4 | missing unhappy path | R5.S6, R12.S1 | evaluated | found — F27: store failure; F32: embeddings breaker OPEN |
| SH5 | storage without Data design | spend state, breaker spans | evaluated | found — F30, F37; the six D1 tables hold no spend state |
| SH6 | contract gap between tasks | 4/5↔6, 5↔9↔10, 7↔9, 11↔R9.S3 | evaluated | found — F26, F28, F32, F33, F36, F37 |
| SH7 | invariant without guard or failing test | invariants 2, 6 | evaluated | found — F28: the sanitize guard lands after the egress tasks; F35: wording; guards and tests otherwise present |
| SH8 | task drifting into a non-goal | all 13 tasks | evaluated | not found — every task Req-tagged; coverage complete (37 scenarios, each in one task Acceptance and one lock set) |

## Findings

### F26 evaluated BLOCK
Check: A4, SH2, SH6.
R5.S6 retries mid-stream. The primary model already sent `token` events. The fallback model starts a new answer. The SSE contract has no event that discards the partial text. The UI cannot tell whether to append or replace. Two implementations both satisfy the text.
Where: specs/qa-service/spec.md:56-58; proposal.md:48; specs/web-ui/spec.md:8.
Condition: the primary model fails after the first token; the pipeline retries with CHAT_FALLBACK_MODEL.
Fix: name the client sequence. Retry only before the first token, or add a reset event and an R8 rule.

### F27 evaluated BLOCK
Check: A4, SH3, SH4, SH6.
The IF clause covers only primary chat failure. The THEN clause adds D1 write failure. A store failure with a healthy model does not match the IF. The error Trace goes to D1, the failed store. Async D1 writes cannot gate a synchronous SSE error. The client holds a complete answer that the store does not save.
Where: specs/qa-service/spec.md:56-58,74-76; proposal.md:64.
Condition: D1 rejects the turn write after the answer stream completes.
Fix: split the store-failure scenario. Name the error sequence after `done`. Make the D1 trace best-effort; stdout authoritative.

### F28 evaluated BLOCK
Check: A2, SH6, SH7.
Task 4 builds the sanitized retrieval query. Task 5 sends the question to the LLM. Task 6 ships the sanitizer and depends on task 5. The sanitizer lands after its consumers. The CP2 skeleton lists sanitize after guard. R5.S4 requires sanitize before any LLM call. The locked R4.S2 test will encode raw text as sanitized.
Where: tasks.md:24,28,34,74; specs/qa-service/spec.md:25-27,48-50.
Condition: task 4 locks R4.S2 before the sanitizer exists; task 5 calls the model with raw text.
Fix: move the sanitizer before task 4, or split task 6. Correct the CP2 stage order.

### F29 evaluated BLOCK
Check: A2, SH3.
CP3 locks R5.S5. R5.S5 measures against the deployed service. Deploy is task 12 and locks at CP5. Task 8 defers only R6.S2. This is the pass-1 F4 class on a new scenario.
Where: tasks.md:45-46,77,83; specs/qa-service/spec.md:52-54.
Condition: CP3 requires R5.S5 GREEN; no deployed URL exists yet.
Fix: defer the R5.S5 lock to CP 12-13, or name a local proxy measurement.

### F30 evaluated BLOCK
Check: A1, A4, A5, SH3, SH5.
R12.S3 gates on projected monthly spend. No rule defines the projection. No D1 table holds spend state. The container scales to zero and loses memory state. Multiple instances do not share a counter. Async trace writes lag the hard 100% gate. D019 says daily spend cap; R12.S3 says monthly projection.
Where: specs/qa-service/spec.md:97-99; proposal.md:45,64; docs/decision-log.md:23.
Condition: a new instance starts after scale-to-zero; the counter reads zero; the cap never fires.
Fix: name the spend source and the projection rule. Add a durable counter or a bounded-staleness D1 read. Align D019.

### F31 evaluated DEGRADE
Check: A4, SH2.
The 50% rule has no minimum sample count. One error in one request is 100%. The breaker opens on a single failure. The text does not name which failures count. A 429 capacity error triggers the R5.S6 retry. The same 429 can also open the breaker.
Where: specs/qa-service/spec.md:89-91; tasks.md:39.
Condition: low traffic; one timeout inside the 30 s window.
Fix: name a minimum sample count and the counted failure classes. Include or exclude 429 by name.

### F32 evaluated DEGRADE
Check: SH4, SH6.
The embeddings breaker has no fallback. The abstention gate needs the cosine score. R12.S1 says fail fast to fallback/error. Only chat has a fallback model. The text does not name the embeddings-OPEN behavior. BM25 alone cannot run the gate.
Where: specs/qa-service/spec.md:89-91,40-42.
Condition: the embeddings breaker opens; a question arrives.
Fix: name the behavior: an SSE error, or BM25-only retrieval with a named gate rule.

### F33 evaluated DEGRADE
Check: A3, SH1, SH6.
Task 7 caps output at 600 tokens. D019 names a per-request token cap. No R12 scenario states the cap. The Testing Strategy lists no token-cap test. /tests locks scenarios. The cap stays unlocked.
Where: tasks.md:39,86; docs/decision-log.md:23; specs/qa-service/spec.md:87-99.
Condition: the model emits more than 600 tokens; no locked test fails.
Fix: add an R12 scenario for the token cap and a Testing Strategy item.

### F34 evaluated DEGRADE (guess R12.S2 — user decision)
Check: A4 (guess).
A reasonable user can choose explicit refusal. The scenario answers from context or abstains. Refusal can flag the injection attempt for the agent. The user must confirm the policy at the gate. This pass does not settle it.
Where: specs/qa-service/spec.md:93-95.
Condition: the question embeds override instructions.
Fix: user confirms answer-or-abstain, or explicit refusal with a reason code.

### F35 evaluated DEGRADE
Check: A7, A8, SH7.
Invariant 6 says the agent answers only from retrieved context. R4.S2 gives the model the last 6 turns. A follow-up answer uses history. A strict locked test fails correct follow-ups. The never-leaks claim covers all inputs; the probe set is finite. Task 7 names no A7 limit class for injection.
Where: specs/qa-service/spec.md:107,25-27; tasks.md:39,86.
Condition: the test author reads "only from retrieved context" literally.
Fix: write "retrieved context and session history". Add an A7 limit class and a labelled probe set to task 7.

### F36 evaluated DEGRADE
Check: A5, SH6.
Task 11 names nemotron-3-120b-a12b as a quality-switch option. D015 names gpt-oss-120b only. R9.S3 names gpt-oss-120b only. No decision logs nemotron. The task exceeds the locked scenario.
Where: tasks.md:57; specs/eval/spec.md:14-16; docs/decision-log.md:19,23.
Condition: the implementer wires two quality fallbacks; the eval gate tests one.
Fix: remove nemotron from task 11, or log a decision amendment.

### F37 evaluated DEGRADE
Check: SH5, SH6.
R12.S1 spans the breaker transitions. The spans table requires trace_id. A background probe has no turn trace. The text does not name the probe trigger. A lazy probe on the next request has a trace. A timer probe does not.
Where: specs/qa-service/spec.md:89-91; proposal.md:45.
Condition: the cooldown ends with no active request; a timer probe writes a span.
Fix: name a lazy probe, or name the span attachment for background transitions.

### F38 evaluated DEGRADE (mechanical)
Check: A1, A2 (mechanical).
The restructure left stale numbers in the proposal. The pre-mortem cites task 10 for eval, task 7 for keep-warm, task 12 for the cut matrix. The current tasks are 11, 8, 13. Self-check A1 says 12 tasks. Self-check A2 lists the old dependencies. The budget line says 4 checkpoints. The gate guess list omits R12.S2.
Where: proposal.md:60,61,63,69,70,77,79.
Condition: a reader follows the pre-mortem to the wrong task.
Fix: refresh to 13 tasks and 5 checkpoints. Add R12.S2 to the guess list.

### F39 evaluated DEGRADE
Check: SH3.
CP5 locks R2.S2 from a CF-observed nightly run. The cron fires at 03:00 UTC. The deadline is December 16 afternoon. A deploy after the last 03:00 window leaves no observable run. The lock cannot close in time.
Where: tasks.md:83; specs/corpus/spec.md:24-26.
Condition: task 12 deploys on December 16 morning.
Fix: name fallback evidence: a workflow_dispatch run plus the schedule grep. Or deploy before the 03:00 window.

## Regression check (settled pass-1/2 fixes)

| Settled | Evidence | State |
|---|---|---|
| F1 spans.created_at + FK/indexes | proposal.md:45 | holds |
| F2 agentId exempt in invariant 2 | qa-service:103 | holds |
| F3 R4.S3 API-only; new-session in R8.S2 | qa-service:29-31; web-ui:10-12 | holds |
| F4 R2.S2/R6.S2 lock at final checkpoint | tasks.md:16,46,83 | holds for R2.S2/R6.S2; the same class reappears on R5.S5 → F29 (new surface) |
| F5 SSE contract + routes | proposal.md:48 | holds; the mid-stream gap is new → F26 |
| F6 fixed judge + rubric + denominator 50 + advisory gate + spot check outside exit | eval:11-12 | holds; judge glm-5.3 authorized by D019 (decision-log.md:23); JUDGE_MODEL in env contract (proposal.md:49); cost estimate includes judge (tasks.md:61) |
| F7 calibration split + cosine basis | tasks.md:29; qa-service:40-42 | holds |
| F8 contract re-dump + drift gate | tasks.md:49-50 | holds |
| F9 scaffold owns 0001 | tasks.md:61 | holds |
| F10 env contract + D1 test target | proposal.md:49; tasks.md:24 | holds; CHAT_FALLBACK_MODEL and JUDGE_MODEL added |
| F11 global bucket, burst 20, k6 ramp | qa-service:63-65 | holds |
| F12 URL canonicalization + differential | qa-service:38; tasks.md:35 | holds |
| F13 error scenarios exist | qa-service:56-58 | holds; the rewritten text adds new gaps → F26/F27 |
| F14 feedback comment sanitized | qa-service:78-80 | holds |
| F15 agent-scoped read + invariant 5 | qa-service:23,106; proposal.md:31 | holds |
| F16 NFR measurement methods | tasks.md:46,86 | holds |
| F17 default CHAT_MODEL + switch path | proposal.md:49; eval:16 | holds |
| F18 ingestion source path | tasks.md:8; proposal.md:47 | resolved — both name the archive paths |
| F19 scaffold stub routes | pass-2 receipt; scaffold unchanged | holds (out of pass-3 scope) |
| F20 ≤10% silent-loss limit | tasks.md:16 | holds |
| F24 verify files owned | tasks.md:40,50,58,62,67 | holds; check-openapi-drift.sh stays scaffold-owned per pass 2 |
| F25 "top 5" wording | proposal.md:33 | resolved — "top 5, ≤2 per article" |
| F21/F22/F23 guesses | proposal.md:85; source tags user | settled at the revision-3 acceptance round; not re-reported |
| D008 price note | tasks.md:61 uses D015/D019 pricing | accepted as history per pass 2 |

Judge-change verdict: no regression. The glm-5.3 judge is paid and eval-only (D019). The chat path keeps the free-plan 300 rpm (D015). The 20 rpm judge limit does not touch Q1. The ~$0.34/run cost sits inside the D008 headroom; task 12 counts it.

## User gate

R12.S2 is the only guess scenario (F34). The user confirms it at the Phase 4 gate. This pass does not settle it.

## Out of scope for this pass

Settled pass-1/2 findings are not re-reported. The scaffold change, the settled corpus/auth/session/eval surfaces, and the D014 wording note (pass 2, semantics correct) stay as they are.