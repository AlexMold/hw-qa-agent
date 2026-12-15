# Test Author — 2nd amendment stop report (CP1, user-approved)

Status: **DONE** — 2nd TEST_DEFECT amendment applied, gate GREEN for test_auth.py, lock updated and validated, both commits landed. No arbiter run: the user is the arbiter (explicit approval recorded as "2nd amendment, user-approved").

## The defect and the exact change

`tests/backend/test_auth.py::test_r3_s2_bad_tokens_generic_401` built the tampered variant as `jwt_sign({**payload, "agentId": "mallory"}, TEST_JWT_SECRET)` — re-signed with the CORRECT secret. For stateless JWT (D014) that is a cryptographically valid token; requiring 401 for it was wrong.

Fix (user-specified, minimal): modified payload keeps the ORIGINAL signature of `good`, no re-sign. Diff of commit `9db50fe` (12 insertions, 1 deletion, one file):

- imports: `+import json`, `+b64url` added to the existing `from harness import (...)` list.
- tampered construction replaced:

```python
# tampered: modified payload keeps the ORIGINAL signature (no re-sign), so
# stateless HS256 verification must reject it (2nd amendment, user-approved)
gh, _, gs = good.split(".")
tampered = (
    gh
    + "."
    + b64url(json.dumps({**payload, "agentId": "mallory"}, separators=(",", ":")).encode())
    + "."
    + gs
)
```

No other token variant, no assertion, no other test touched. The `for bad in (...)` loop and the `401` + `{"error":"unauthorized"}` assertions are byte-identical (visible in `git show 9db50fe`). No local helper needed — harness `b64url` + stdlib `json` suffice. Auth stays STATELESS; no token registry added or removed here (registry removal is the next Implementer run's job).

## Signature-mismatch proof (var/amend2-check.py, git-ignored scratch)

`backend/.venv/bin/python var/amend2-check.py` → `OK: tampered payload=mallory, original signature kept, HS256 verification fails`. Asserts: payload agentId=mallory; signature segment equals the original `good` signature; `jwt_signature_ok(tampered, TEST_JWT_SECRET)` is False; `good` still verifies; only agentId differs.

## Gate result (honest)

`timeout 60 sh tests/run-locked.sh tests/backend/test_auth.py` → **6 passed, 1 warning in 2.88s, EXIT=0**. The uncommitted Implementer auth middleware is wired far enough that all six auth scenarios pass — no 501s in this file. CP1's other locked file (`tests/cli/test_ingest.py`) was NOT run; live-crawl evidence remains Implementer work.

## Trace-check

`node /workspace/tools/trace-check.mjs build-support-qa-mvp` → **TRACE: PASS 37 scenario(s) covered by 20 test file(s)**, EXIT=0.

## Commits and lock

| commit | content |
|---|---|
| `9db50fe847d4472e3ee7556041eb242ce0e6dfd3` | tests/backend/test_auth.py only (explicit path) |
| `0185850` | test-lock.json + reviews/test-amendments.md only (explicit paths) |

- `lockCommit` = **9db50fe847d4472e3ee7556041eb242ce0e6dfd3**.
- `redCommit` = **f1559d5078226e9b8d93b7a8fd3b3e124d38d349** unchanged.
- `lockedFiles`, `serialCommand`, `checkpoints` unchanged.
- Fail-closed validation (`var/validate-lock.py`): **LOCK_VALIDATION: PASS** — exactly 5 keys, both SHAs resolve, checkpoints 1..5 subsets of lockedFiles covering all 15 test files, 20 locked paths, `red@` header matches gates-tests.log.

## Amendment row (reviews/test-amendments.md, append-only)

| # | Checkpoint | Test | Reason | Old Commit | New Commit | Arbiter |
|---|---|---|---|---|---|---|
| 2 | 1 | test_r3_s2_bad_tokens_generic_401 (tampered variant) | 2nd amendment, user-approved: tampered was re-signed with the correct secret = valid stateless JWT per D014; changed to modified payload with ORIGINAL signature (no re-sign); auth stays stateless, no token registry | 4d29648 | 9db50fe | user decision (no arbiter) |

## Hygiene

- `.context/` guard before each commit: `git status --porcelain | grep -F '.context'` printed nothing (exit 1).
- Writes limited to: tests/backend/test_auth.py, test-lock.json, test-amendments.md, this report, var/amend2-check.py (git-ignored). No product code, no registry removal, no tasks [x], no specs/proposal/decision-log edits, no subagents.
- Uncommitted Implementer work (corpus/, ingest/, backend auth incl. issued_tokens registry + D025 row, nightly.yml, modified main.py/contracts/gates.sh, backend/tests/*) left untouched and uncommitted.
- No command over 60 s (gate 2.88 s; trace-check ~1 s).
- This report and `test-author-amend-2-prompt.md` left untracked for Coordinator retention (commit scope fixed to the paths above).

children closed: n/a
