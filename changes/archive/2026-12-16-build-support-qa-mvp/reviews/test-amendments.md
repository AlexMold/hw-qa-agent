# Test amendments — build-support-qa-mvp (append-only)

| # | Checkpoint | Test | Reason | Old Commit | New Commit | Arbiter |
|---|---|---|---|---|---|---|
| 1 | 1 | test_i1_agentid_only_from_verified_claims | CP2 behavior (chat+sessions, tasks 5-6) mis-mapped into CP1 file test_auth.py; relocated to test_sessions.py (CP2), body unchanged | 7d740e3 | c2ae9ff | test-defect-arbiter-1 (PASS) |
| 2 | 1 | test_r3_s2_bad_tokens_generic_401 (tampered variant) | 2nd amendment, user-approved: tampered was re-signed with the correct secret = valid stateless JWT per D014; changed to modified payload with ORIGINAL signature (no re-sign); auth stays stateless, no token registry | c2ae9ff | 1688376 | user decision (no arbiter) |