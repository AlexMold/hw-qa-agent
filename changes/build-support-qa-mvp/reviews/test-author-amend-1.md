# Test Author amendment stop report 1 - build-support-qa-mvp (Checkpoint 1, TEST_DEFECT)

Status: **COMPLETE** - one autonomous amendment executed per arbiter verdict `reviews/test-defect-arbiter-1.md` (PASS). Move done, body byte-identical, RED re-confirmed in both files, TRACE PASS, manifest updated and validated, two commits by explicit path. No blocker. Max 1 amendment per Checkpoint - this is CP1 amendment #1.

## The move (body unchanged)

- `test_i1_agentid_only_from_verified_claims` cut from `tests/backend/test_auth.py` (CP1) and appended verbatim to `tests/backend/test_sessions.py` (CP2). Diff: 20 deletions / 20 insertions, two files, nothing else.
- Byte-identity proved: function extracted from pre-edit `git show HEAD:tests/backend/test_auth.py` compared to the appended block in `test_sessions.py` -> identical (assertion text, docstring, in-body `from harness import parse_sse` all preserved). Invariant I1 lock intact.
- No import changes needed: `do_login`, `bearer` already imported in `test_sessions.py`; `parse_sse` imported in-body; fixtures `client`, `login`, `index_ready` shared in `tests/conftest.py`. No other test touched.

## RED confirmation (live, current partial tree)

- CP1: `sh tests/run-locked.sh tests/backend/test_auth.py` -> exit **1**, **1 failed, 5 passed in 2.89s**. Sole failure `test_r3_s2_bad_tokens_generic_401`: `AssertionError: token variant accepted: 501` (bad-token 401 needs the task 3 middleware; chat route still a 501 stub). The other five pass against the uncommitted Implementer auth work in the tree - expected partial state, not a defect. `test_i1_agentid_only_from_verified_claims` is NO LONGER in `test_auth.py` (6 tests remain, was 7).
- CP2: `sh tests/run-locked.sh tests/backend/test_sessions.py` -> exit **1**, **8 failed in 4.10s**. `test_i1_agentid_only_from_verified_claims` still RED in its new home: `tests/backend/test_sessions.py:147: AssertionError: assert 501 == 200` ("chat missing behavior") - same 501-stub RED signature as at the red commit.

## trace-check

`node .../plan-first/scripts/trace-check.mjs build-support-qa-mvp` -> **TRACE: PASS 37 scenario(s) covered by 20 test file(s)** (test-lock.json lockedFiles). Invariant I1 still covered: positive face now `tests/backend/test_sessions.py:139` (CP2 locked member); 401 faces stay in `tests/backend/test_auth.py` (`test_i1_product_routes_require_jwt:109`, `test_r3_s2_bad_tokens_generic_401`).

## Commits (explicit paths only)

- `4d29648707f50054a8c72e6456b48978f8d8c9d2` - tests/backend/test_auth.py + tests/backend/test_sessions.py (the amended locked tests).
- `19b5386` - changes/build-support-qa-mvp/test-lock.json + changes/build-support-qa-mvp/reviews/test-amendments.md.
- Uncommitted CP1 Implementer work (corpus/, ingest/, backend auth, etc.) untouched and NOT committed. Locked paths clean: `git diff --quiet 4d29648 HEAD -- tests/ web/e2e/ web/playwright.config.ts` and same vs worktree -> both exit 0.

## test-lock.json (validated fail-closed)

- `lockCommit` = **4d29648707f50054a8c72e6456b48978f8d8c9d2** (commit holding the amended locked tests).
- `redCommit` = **f1559d5078226e9b8d93b7a8fd3b3e124d38d349** unchanged (original proved RED, matches `red@` header in gates-tests.log).
- `lockedFiles`, `serialCommand`, `checkpoints` byte-identical to pre-amendment (programmatic comparison vs HEAD version). test_auth.py stays CP1, test_sessions.py stays CP2 - no remap needed.
- Validation PASS: exactly five keys; both SHAs resolve (`git cat-file -e <sha>^{commit}`); checkpoints 1..5 present and subsets of lockedFiles.

## Amendment row (reviews/test-amendments.md, append-only)

| # | Checkpoint | Test | Reason | Old Commit | New Commit | Arbiter |
|---|---|---|---|---|---|---|
| 1 | 1 | test_i1_agentid_only_from_verified_claims | CP2 behavior (chat+sessions, tasks 5-6) mis-mapped into CP1 file test_auth.py; relocated to test_sessions.py (CP2), body unchanged | f1559d5 | 4d29648 | test-defect-arbiter-1 (PASS) |

## Hygiene

- `.context/` local-only respected: `git status --porcelain | grep -F '.context'` prints nothing; full-history `git log --name-only | grep -F '.context'` prints nothing. No `.context` content quoted anywhere.
- Writes limited to: the two test files, test-lock.json, test-amendments.md, this stop report. No product code, no tasks [x], no specs/proposal/decision-log edits, no subagents.
- No command ran over 60 s (test runs 2.89 s / 4.10 s; trace-check ~1 s).
- This report and `test-author-amend-1-prompt.md` left untracked for Coordinator retention (commit scope was fixed to the four paths above).

children closed: n/a