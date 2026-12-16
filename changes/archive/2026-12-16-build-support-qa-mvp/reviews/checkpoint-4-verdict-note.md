# Coordinator verdict note — Checkpoint 4 (build-support-qa-mvp)

## Decision: act on computed verdict = PASS

`review-verdict.mjs adversarial-checkpoint-4.md --mode adversarial` → **PASS** (claimed PASS ==
computed PASS, no violation). First-round valid PASS (aggregation formula + C15 encoding rule +
table-format rule in the prompt upfront).

The reviewer genuinely verified the graded eval core:
- **Citation precision recomputed** from eval-details.jsonl: macro 0.9000 (45.0/50), EXACTLY at
  the gate, NOT rounded up. 5 in-corpus questions scored 0.0 (abstained/error/hallucinated), 45
  scored 1.0. Denominator 50 macro confirmed.
- **Gold authoring rev2 legitimate**: 4 questions clarified + 2 references enriched; all
  expected_citations verified against corpus/index/manifest.json (present). Genuine clarifications,
  not gaming. Calibration split (24 rows, disjoint ids) human-authored labels — circular
  calibration ruled out.
- **Guardian marker expansion** (team/employee/IRS/Stripe): locked differential tests hold with
  human-labelled ground truth; advisory_coverage 1.0 (30/30) verified from eval-details.
- Judge FIXED @cf/zai-org/glm-5.3 (D019), rubric pinned v1; quality-switch rerun gpt-oss-120b
  0.78 < gemma 0.88 recorded honestly (eval-fallback.json, exit 1, primary kept).
- C7 utcnow()→datetime.now(UTC) resolved (task 11); C12 feedback rating removed; contract debt
  SSE error {message}→{code} reconciled per proposal. C8 D015/D019/D020/D024 verified.
- C15 all triggers companions/named limits (cost INTEGER micro-USD, UTC, stdout-authoritative
  recovery R5.S6, judge backoff eval-only single-runner, MAX_PENDING_SPANS=100, eval concurrency 4
  named reason, parse_verdict try/except JudgeError, SSE try/catch).
- S4 no PII in logs (comment_sanitized, question_hash SHA256, eval-details sanitized).
- Eval latency (ttft 8488 ms / total 10246 ms) honestly labelled LOCAL harness-inflated
  (concurrency 4 + judge backoff); production NFR R5.S5 deferred to Checkpoint 13-14. retrieval_p95
  366 ms noted (local incl. live embed RTT, near ≤300 ms target).

## Gates (Coordinator-verified)

- GATE_LOG: PASS (gates@31bb7ba green matches HEAD 3e4348e, red@e61efe6 precedes/ancestor).
- LOCK_GATE: PASS (20 locked paths clean against lockCommit 9db50fe).
- CP4 locked gate: 7 pytest + 3 e2e GREEN (R9.S1-S3, R7.S1-S3, R8.S1-S3). CP1-4 serial: 47 pytest
  + 3 e2e GREEN (no regression). Full serial 9 failures ALL in tests/cli/test_platform.py (CP5).
- Genuine live eval via env Workers-AI token: acceptable 0.88 (44/50), precision 0.90, abstention
  10/10, advisory 1.0, exit 0, cost $0.052277, threshold 0.6005 calibrated on the labelled split.

## Outcome

PASS → no new debt rows. C7/C12/contract debts resolved by task 11. Tasks 10-12 [x] +
"Checkpoint after tasks 10-12" box [x]. Auto-advance to Checkpoint 5 (tasks 13-14: deploy to
Cloudflare + cost, docs + proposal + cut matrix + prompts). NOTE: task 13 deploy needs a mechanism
beyond the Workers-AI-only child token (deploy impossible by design) — Coordinator to resolve.