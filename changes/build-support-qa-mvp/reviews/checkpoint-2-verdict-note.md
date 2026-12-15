# Coordinator verdict note — Checkpoint 2 (build-support-qa-mvp)

## Decision: act on computed verdict = PASS

`review-verdict.mjs adversarial-checkpoint-2.md --mode adversarial` → **PASS** (claimed PASS ==
computed PASS, no violation). The fresh reviewer genuinely engaged the substance: C15 all
triggers (a-i) checked with companions/named limits — fetch timeouts (60s/30s), money float
intermediate but INTEGER-stored per D024 + D015 free-tier named limit comment, UTC date/time,
R5.S6 best-effort recovery for 2+ writes, JSONDecodeError + success-field validation, explicit
sort comparator, single-process retry (no thundering herd). C16 invariants I1/I2/I3/I5 enforced
+ covered by failing-when-violated locked tests. C13 real implementations (WorkersAI REST,
HybridSearcher numpy+FTS5+RRF, D1Store SQLite+REST). All required pass, zero optional findings.

## Two reviewer rounds

| round | report | claimed | computed | outcome |
|---|---|---|---|---|
| 1 | adversarial-checkpoint-2-void1.md | DEGRADE | BLOCK (C15 required fail F1/F2) | VERDICT_MISMATCH (under-claim) + C14 invented row → voided |
| 2 | adversarial-checkpoint-2.md | PASS | PASS | valid, no violation → accepted |

Round 1 marked C15 `fail` while judging F1/F2/F5 DEGRADE-level (named limits / R5.S6 spec basis).
Round 2 applied the C15 encoding rule: companions/named limits present → pass. Substance stable.

## Coordinator-observed contract gap (recorded as debt, not blocking)

Round 1 flagged F3: SSE `error` payload key. Coordinator VERIFIED it is real:
- proposal.md Data Design (line 50) specifies `error {code}`.
- backend/src/taxdome_qa/rag/pipeline.py emits `{"message": …}` at 4 sites (L201/211/250/258).
- locked tests/backend/test_pipeline.py assert the error EVENT NAME only (`"error" in
  event_names`), NOT the payload key — so the oracle does not pin {code} vs {message}.
The round-2 PASS review did not flag this (its C7 covered generic domain names, not the payload
key). The error event functions and all locked tests pass, so it does not block CP2. Recorded in
docs/known-debt.md (contract, mvp-cp2): reconcile the payload key to `{code}` per the approved
proposal at task 11 (contract re-dump) BEFORE task 12 (web UI consumes the error event), or amend
the proposal Data Design. FPF: named, not papered over.

## Gates (Coordinator-verified)

- GATE_LOG: PASS (gates@fd00876 green, red@5618eca precedes/ancestor; TDD red@ 17/17 fail → GREEN).
- LOCK_GATE: PASS (20 locked paths clean against lockCommit 9db50fe).
- CP2 serial locked gate: 17/17. Full CP1+CP2 serial: 27/27 (no regression). gates.sh: 11 gates
  + negative smokes. anti-slop: exit 0. Live smoke via env Workers-AI token (bge-m3 1024d,
  gemma + glm chat OK); fd00876 fixed OpenAI-compatible stream chunk parsing.