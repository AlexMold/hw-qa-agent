# Test Defect arbitration 1 — build-support-qa-mvp (Checkpoint 1)

reviewedBy: Test Critic (arbiter) | subject: tests/backend/test_auth.py::test_i1_agentid_only_from_verified_claims asserts Checkpoint 2 behavior but test-lock.json maps the file to checkpoint 1 | window: 2026-12-15, after Test Author stop 2, before CP1 green | inputs: changes/build-support-qa-mvp/test-lock.json, changes/build-support-qa-mvp/tasks.md, changes/build-support-qa-mvp/specs/qa-service/spec.md, tests/backend/test_auth.py, tests/backend/test_sessions.py, tests/backend/test_pipeline.py, tests/conftest.py

Read-only arbitration. No file edited except this report. No commit. No subagent. No command ran over 60 s.

## Defect

test_i1_agentid_only_from_verified_claims posts a valid token to POST /api/chat and asserts status 200 plus a done SSE event that carries session_id. It then calls GET /api/sessions/{id} and asserts agent_id equals the JWT agentId. tasks.md assigns /api/chat to task 6 (Req R5) and /api/sessions to task 5 (Req R4). Both tasks sit in Checkpoint 2 (tasks 4 to 6). test-lock.json maps tests/backend/test_auth.py to checkpoint 1 (tasks 1 to 3). At Checkpoint 1 a valid token passes the task 3 auth middleware and reaches the scaffold 501 stub. The test then fails on 501, not 200. The test can never be green at Checkpoint 1.

## Check table

| # | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | Is the defect a real test bug: CP2 behavior mapped into a CP1 file | required | evaluated | pass F-none. Confirmed. The test needs a 200 answer from POST /api/chat and a 200 read from GET /api/sessions. tasks.md puts chat in task 6 Req R5 and sessions in task 5 Req R4, and the checkpoint after tasks 4-6 lists R4.S1 to R4.S3 and R5 scenarios as the green set. The lock manifest holds tests/backend/test_auth.py in checkpoint 1 under tasks 1 to 3. At CP1 both routes are scaffold 501 stubs, so the first assert fails with 501. The six other tests in the file need only task 3 behavior: R3.S1 login itself, R3.S2 middleware rejection of bad tokens before the 501 handler, R3.S2 login rate limit, R3.S3 fail fast, and the I1 no-token face that asserts 401, not 501. Exactly one test is mis-mapped. |
| A2 | Is the fix unambiguous: relocate one test to a CP2-mapped file and keep test_auth.py at CP1 for R3 | required | evaluated | pass F-none. The fix moves one test and changes no assertion. Both candidate files, tests/backend/test_sessions.py and tests/backend/test_pipeline.py, already sit in test-lock.json checkpoint 2, so the manifest file sets stay valid and no manifest edit is needed. The fixtures the test uses (client, login, index_ready) are shared in tests/conftest.py and both candidate files already use them; parse_sse comes from tests/harness.py through an in-body import. The test body locks the exact spec invariant text: agentId scope comes only from verified claims, never a client-supplied id. tests/backend/test_sessions.py is the natural home because the final assertion checks the stored session agent_id and that file already holds invariant I5 and the R4.S1 agent_id assertion; tests/backend/test_pipeline.py is equally valid for checkpoint correctness. The file choice is placement, not semantics: the delta constrains the checkpoint, not the file. The alternative fix, remapping test_auth.py itself to checkpoint 2, is wrong: the CP1 green list requires R3.S1 to R3.S3 in that file and the task 3 verify line runs pytest on it. One test, one amendment, one checkpoint. |
| A3 | Does the defect contradict the approved Change, or is it purely a checkpoint-mapping bug | required | evaluated | pass F-none. No conflict. The spec invariant I1 prescribes the test as: a tampered or expired token gets 401, and a client-supplied agentId is ignored. The 401 half is CP1 behavior and stays locked in test_auth.py through test_r3_s2_bad_tokens_generic_401 and test_i1_product_routes_require_jwt. The agentId-ignored half needs a route that persists agent_id; chat and sessions first provide that at CP2. tasks.md task 3 ships the guard (auth middleware) and the CP1 green list uses scenario IDs only, R1.S1 to R3.S3, and lists no invariant test. No spec text requires the positive face green at CP1. The test content matches the spec exactly. Only the lock manifest placement is wrong, so this is purely a checkpoint-mapping bug. |

Computed verdict: all three rows support an autonomous amendment. The verdict line below equals the computed verdict.

## Evidence (paths relative to repo root)

- Manifest: changes/build-support-qa-mvp/test-lock.json. checkpoint 1 holds tests/cli/test_ingest.py and tests/backend/test_auth.py. checkpoint 2 holds tests/backend/test_sanitize.py, tests/backend/test_sessions.py, and tests/backend/test_pipeline.py.
- Tasks: changes/build-support-qa-mvp/tasks.md. Task 5 delivers GET /api/sessions/{id} (Req R4). Task 6 delivers the chat pipeline (Req R5). The checkpoint after tasks 1-3 requires green R1.S1 to R3.S3. The checkpoint after tasks 4-6 requires green R5.S4, R4.S1 to R4.S3, R5.S1, R5.S2, R5.S6.
- Spec: changes/build-support-qa-mvp/specs/qa-service/spec.md. R4.S1 states session.agent_id matches the JWT agentId. The Invariants section defines I1 with guard auth middleware and test: tampered or expired token gets 401, client-supplied agentId ignored.
- Tests: tests/backend/test_auth.py holds seven tests. Six are CP1-observable. test_i1_agentid_only_from_verified_claims is the last test and asserts 200 from chat, a done event, and agent_id from the session read.
- Fixtures: tests/conftest.py defines client, login, token, and index_ready as shared fixtures.
- RED consistency: the Test Author stop 2 gate log records all 56 pytest failures as AssertionError on 501 stubs, which matches this defect at the red commit.

## Notes for the Coordinator

- Amendment scope: move test_i1_agentid_only_from_verified_claims from tests/backend/test_auth.py to tests/backend/test_sessions.py (preferred, R4 home) or tests/backend/test_pipeline.py. Keep the test body unchanged. Edit no key in test-lock.json: both target files are already checkpoint 2 members and test_auth.py stays a checkpoint 1 member.
- After the amendment, re-run the checkpoint 1 file set with `sh tests/run-locked.sh tests/backend/test_auth.py` and confirm the moved test still fails RED in its new file at the stub state. Re-run trace-check and confirm 37 scenarios with invariant I1 still covered.
- The untracked prompt file changes/build-support-qa-mvp/reviews/test-defect-arbiter-1-prompt.md follows the prompt-retention rule; commit it with this report.

verdict: PASS
