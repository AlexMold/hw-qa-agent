# Spec critic pass 4 (recheck) — build-support-qa-mvp

change: build-support-qa-mvp | pass: 4 (recheck, revision 5) | reviewer: spec-critic (fresh context) | date: 2026-12-15
scope: ONLY the resolution of pass-3 findings F26–F39 in revision 5 — qa-service R5.S1/R5.S6/R12.S1/R12.S3/invariant 6, eval R9.S3, the 14-task/5-checkpoint restructure (sanitizer at task 4 before consumers), proposal Data design spend + SSE pre-token rule + refreshed numbers, D020. F34 (R12.S2) is a user-gate guess; this pass does not settle it. Settled pass-1/2/3 findings are not re-reported. New requirements-class findings are raised only for a regression introduced by a fix.
aggregate: **PASS** — 13 of 14 findings resolved (F26–F33, F35–F39). F34 stays at the user gate. No regression found.
Stop: one pass. A recheck names only the failing IDs given.
Evidence paths are relative to the repo root. `spec.md` lines refer to `changes/build-support-qa-mvp/specs/<capability>/spec.md`; `tasks.md` and `proposal.md` refer to `changes/build-support-qa-mvp/`.

## Checks A1–A8 (revision-5 surface)

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | tasks 4, 8, 9, 11; R12.S3 | evaluated | PASS — spend source and staleness named (spec.md:100-101; decision-log.md:24); token-cap test present (tasks.md:93); proposal numbers match tasks.md |
| A2 | dependency order | tasks 4–6; CP lock sets | evaluated | PASS — sanitizer task 4 ships before consumers 5/6 (tasks.md:24-25,31,35); R5.S5 locks at CP13-14 after deploy task 13 (tasks.md:53,90) |
| A3 | Testing Strategy gap | resilience surface | evaluated | PASS — token cap, breaker min sample, 429 exclusion, embeddings-OPEN, lazy probe, injection probes, spend SUM, pre-token fallback, post-done store failure all listed (tasks.md:93) |
| A4 | vague acceptance | R5.S6, R12.S1–S3 | evaluated | PASS — pre-token retry and store-failure split defined (spec.md:57-60); trip rule complete (spec.md:92); MTD spend source named (spec.md:100). R12.S2 stays a guess at the user gate (F34) |
| A5 | decision conflict | D019, D020, D015 | evaluated | PASS — D020 clarifies D019 "daily" to monthly (decision-log.md:23-24); nemotron removed; gpt-oss-120b matches D015 and R9.S3 (tasks.md:56; eval/spec.md:16) |
| A6 | scope leak | revised tasks 4–14 | evaluated | PASS — one pass kept; fallback is one retry; judge eval-only; no non-goal drift |
| A7 | refusal space | task 8, R12.S2 | evaluated | PASS — task 8 names the injection limit class and a labelled probe set (tasks.md:47); tasks 1, 2, 4, 6, 7 keep theirs |
| A8 | invariant gap | invariant 6 | evaluated | PASS — invariant 6 now reads "retrieved context and session history" (spec.md:109); guard and probe test named |

## Spec-hole classes (revision-5 surface)

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| SH1 | missing requirement | token cap | evaluated | not found — the ≤600-token cap sits in locked R5.S1 (spec.md:38) and R12.S3 cross-references it (spec.md:101) |
| SH2 | ambiguous SHALL | R5.S6, R12.S1, R12.S3 | evaluated | not found — F26, F30, F31 fixes close the gaps |
| SH3 | untestable scenario | R5.S6, R5.S5, R12.S3, R2.S2 | evaluated | not found — F27, F29, F30, F39 fixes name the sequences, locks and evidence |
| SH4 | missing unhappy path | store failure, embeddings OPEN | evaluated | not found — spec.md:59-60 and spec.md:93 name both paths |
| SH5 | storage without Data design | spend state | evaluated | not found — spend reads query_events.cost MTD; no new table; Data design names it (proposal.md:45) |
| SH6 | contract gap between tasks | 4↔5↔6, 9↔13, 10↔R9.S3, 11↔spend | evaluated | not found — F28, F29, F32, F33, F36, F37 fixes close the gaps |
| SH7 | invariant without guard or failing test | invariants 2, 6 | evaluated | not found — sanitizer precedes egress tasks; invariant 6 wording matches R4.S2; guards and tests present (spec.md:105,109; tasks.md:93) |
| SH8 | task drifting into a non-goal | all 14 tasks | evaluated | not found — 37 scenarios; each sits in exactly one task Acceptance and one checkpoint lock set |

## Findings F26–F39 resolution

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| F26 | mid-stream fallback retry | R5.S6 | evaluated | resolved — retry only BEFORE the first token (spec.md:57-58); post-stream failure emits `error`, no partial Turn; SSE contract repeats the rule (proposal.md:48); task 6 matches (tasks.md:34); D020 logs it (decision-log.md:24). No reset event needed |
| F27 | store-failure sequence | R5.S6 | evaluated | resolved — separate IF for the D1 write failure (spec.md:59-60): answer delivered, stdout trace authoritative, post-`done` `error`, best-effort retry, Turn not complete in D1; task 6 (tasks.md:34), proposal.md:48, CP4-6 (tasks.md:81) and the integration test (tasks.md:93) match |
| F28 | sanitizer after consumers | tasks 4–6 | evaluated | resolved — sanitizer is task 4, Depends: none, "Ships before its consumers (tasks 5, 6)" (tasks.md:23-25); task 5 Depends: 3, 4 and uses the sanitized query (tasks.md:30-31); task 6 Depends: 1, 5 (tasks.md:35); CP4-6 skeleton starts at sanitized retrieve (tasks.md:81); Testing Strategy names the order (tasks.md:93) |
| F29 | R5.S5 locks before deploy | task 9, CP3 | evaluated | resolved — task 9 defers R5.S5 to Checkpoint 13-14 (tasks.md:53); CP7-9 lock set excludes R5.S5 (tasks.md:84); CP13-14 locks it after deploy task 13 (tasks.md:67-69,90) |
| F30 | spend projection undefined | R12.S3, D019 | evaluated | resolved — R12.S3 names D1 SUM(query_events.cost) MTD, bounded staleness ≤60 s, durable across instances and scale-to-zero, alert 80%, 100% → 503 (spec.md:100-101); Data design names the source, no new table (proposal.md:45); D020 active and clarifies D019 "daily" (decision-log.md:24); task 11 feeds cost (tasks.md:60); tests name spend-cap 503 and spend SUM (tasks.md:93) |
| F31 | breaker trip rule | R12.S1 | evaluated | resolved — min sample ≥10 requests/30 s, counted failures = 5xx/timeout/connection, 429 excluded → fallback retry (spec.md:92); task 8 (tasks.md:45), Testing Strategy (tasks.md:93) and D020 (decision-log.md:24) match |
| F32 | embeddings-OPEN behavior | R12.S1 | evaluated | resolved — "embeddings OPEN → SSE error since the cosine gate cannot run" (spec.md:93); task 8 (tasks.md:45), CP7-9 (tasks.md:84) and Testing Strategy (tasks.md:93) match |
| F33 | token cap unlocked | R5.S1, R12.S3 | evaluated | resolved — the ≤600-token cap sits in locked R5.S1 (spec.md:38); R12.S3 cross-references it (spec.md:101); Testing Strategy lists "output ≤600-token cap" (tasks.md:93); CP4-6 locks it (tasks.md:81). The cap lives in R5.S1 instead of a new R12 scenario; the lock and the test close the gap |
| F34 | injection policy guess | R12.S2 | evaluated | deferred to user gate — R12.S2 keeps source: guess (spec.md:95); the proposal guess list includes it (proposal.md:80). This pass does not settle the policy. Gate note: the scenario THEN still reads "answers only from retrieved context" (spec.md:97) while invariant 6 reads "retrieved context and session history" (spec.md:109). The user confirms the policy and aligns this wording at the gate |
| F35 | invariant 6 wording + A7 | invariant 6, task 8 | evaluated | resolved — invariant 6 reads "retrieved context and session history" (spec.md:109); task 8 names the A7 injection limit class and a labelled probe set (tasks.md:47); Testing Strategy lists the probe set (tasks.md:93) |
| F36 | nemotron unlogged | task 10, R9.S3 | evaluated | resolved — task 10 names gpt-oss-120b only (tasks.md:56); R9.S3 names gpt-oss-120b only (eval/spec.md:16); nemotron absent from tasks.md and all specs; it remains only in the revision-5 history note (proposal.md:89) and pass-3 review artifacts |
| F37 | probe span attachment | R12.S1 | evaluated | resolved — lazy half-open probe on the next request, "carrying that turn's trace" (spec.md:93); task 8 (tasks.md:45) and D020 (decision-log.md:24) match; no timer probe exists |
| F38 | stale proposal numbers | proposal.md | evaluated | resolved — pre-mortem cites task 10 eval, task 9 keep-warm, task 14 cut matrix, task 8 breakers, task 6 fallback (proposal.md:61-65), all match tasks.md:55,50,72,44,33; self-check A1 says 14 tasks (proposal.md:70); self-check A2 matches all 14 Depends lines (proposal.md:71); budget says 14 tasks + 5 checkpoints (proposal.md:78); guess list includes R12.S2 (proposal.md:80) |
| F39 | R2.S2 lock cannot close | task 2, CP5 | evaluated | resolved — task 2 names fallback evidence: a workflow_dispatch run + the schedule grep if no 03:00 window occurs before the deadline (tasks.md:16); CP13-14 accepts workflow_dispatch evidence (tasks.md:90); Testing Strategy names the same alternative (tasks.md:93); Verify keeps the schedule grep (tasks.md:15) |

## Regression check (settled surfaces touched by revision 5)

| Surface | Evidence | State |
|---|---|---|
| Scenario coverage | 37 scenarios (corpus 5, eval 3, platform 6, qa-service 20, web-ui 3); each in exactly one task Acceptance and one lock set; lock sets sum 7+7+5+9+9=37 | holds |
| Dependency order | all Depends forward; proposal self-check A2 (proposal.md:71) matches tasks.md line by line | holds |
| Judge surface (F6) | glm-5.3 + pinned rubric + denominator 50 + advisory gate + spot check outside exit (eval/spec.md:11-12; tasks.md:56); JUDGE_MODEL eval-only in env contract (proposal.md:49) | holds |
| Invariant 2 (F2) | agentId exempt, only SanitizedQuestion stored (spec.md:105); task 5 stores the sanitized question (tasks.md:30) | holds |
| Canonicalization (F12) | fragment/trailing-slash/scheme-host rules unchanged (spec.md:38) | holds |
| CF-observed lock pattern (F4) | R2.S2, R6.S2, R5.S5 all lock at CP13-14; local logic locks earlier with named deferral (tasks.md:16,53,90) | holds |
| D019 judge/fallback | unchanged; D020 clarifies only spend/breaker specifics (decision-log.md:23-24) | holds |
| 429 consistency | R5.S6 capacity error → fallback retry (spec.md:57); R12.S1 excludes 429 from breaker counts (spec.md:92); D020 matches | holds |

No fix introduced a regression. No new requirements-class finding.

## User gate

R12.S2 (F34) is the only guess scenario. The user confirms the injection policy at the Phase 4 gate: answer-or-abstain, or explicit refusal with a reason code. The gate also aligns the scenario wording with invariant 6 ("and session history"). This pass does not settle it.

## Out of scope for this pass

Settled pass-1/2/3 findings are not re-reported. The scaffold change, the settled corpus/auth/session/eval/web-ui surfaces, and historical review artifacts stay as they are.
