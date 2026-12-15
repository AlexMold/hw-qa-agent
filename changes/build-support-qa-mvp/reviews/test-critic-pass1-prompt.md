Review only — do not edit files, do not commit, do not run the implementation. Do not spawn subagents. Keep every file inside the repo.
Repo: /workspace/taxdome-help-qa. You are the Test Critic (fresh context) auditing the /tests Locked Test Suite for build-support-qa-mvp (API/UI).
Read: changes/build-support-qa-mvp/test-lock.json, reviews/gates-tests.log, reviews/test-author-stop-2.md, the delta specs (specs/*/spec.md), tasks.md, the locked test files (tests/backend/*, tests/cli/*, tests/conftest.py, tests/harness.py, tests/run-locked.sh, web/e2e/*, web/playwright.config.ts), docs/decision-log.md (active rows).

Audit these FOUR observable criteria — each REQUIRED (failed or notRun = BLOCK):
1. Scenario coverage: EVERY #### Scenario in the delta (37) is exercised by >=1 lockedFiles test naming its ID [R<n>.S<m>]. Run `node /workspace/tools/trace-check.mjs build-support-qa-mvp` → must be TRACE: PASS. EVERY Invariants entry (6 in qa-service) has a test that fails when the invariant is violated.
2. Real dependencies: backend tests invoke the HTTP handler/router (FastAPI app) or the API-facing service entrypoint against a REAL test database (local SQLite from 0001_init.sql). Only external third-party boundaries (Workers AI LLM/embeddings HTTP) may be mocked. Internal services/repositories/DB access exercised for real — a mocked repository proves the mock, not the workflow. Check tests/conftest.py + tests/harness.py for what is real vs mocked.
3. UI contract: frontend tests are Playwright located by data-testid (getByTestId / [data-testid=...]); the Test Author coined the ids; web/playwright.config.ts has a 5000 ms locator/expect timeout default and workers=1.
4. Live RED: the suite runs against the RUNNING app and fails on MISSING BEHAVIOR or missing elements — NOT on a compile error, import typo, or a server that will not boot. Judge from gates-tests.log: the failures must be AssertionError on 501/missing artifacts/missing data-testid, not ImportError/ModuleNotFoundError raised in the test (CLI subprocess ModuleNotFoundError strings inside assertion messages are expected missing-behavior RED). You may re-run `sh tests/run-locked.sh` SOLO to confirm (timeout 60 / gtimeout 60; if it exceeds 60s run backend pytest and Playwright parts separately). Verify the app boots (curl /health 200) so RED is not a boot failure.

ALSO REQUIRED: redCommit validity — `git cat-file -e <redCommit>^{commit}` resolves; `red@<redCommit>` is present in reviews/gates-tests.log with pasted output showing failing BEHAVIOR (not a build/boot error); lockCommit resolves; test-lock.json has exactly five keys; checkpoints cover 1..5 and every path is a lockedFiles member.

Subjective assessment of end-to-end workflow ergonomics BEYOND the delta scenarios is OPTIONAL → DEGRADE (one row in docs/known-debt.md). "I would have tested it differently" is not a BLOCK.
Each check = {subject, criterion, requirement: required|optional, state: evaluated|notRun|notApplicable}. State mandatory. required+(failed|notRun)=BLOCK; optional finding=DEGRADE.
ASD-STE100 Simplified Technical English findings (one idea per sentence, <=20 words per instruction, active voice, copy IDs/paths/numbers verbatim). No command >60s. No search outside the repo.
Write ONE check table | # | Subject | Req | State | Result | (Result starts pass/fail then finding ID), then `verdict: PASS|DEGRADE|BLOCK` (must equal the computed verdict) and the decision-log rows checked. Header: reviewed: <diff@commit> | reviewedBy: Test Critic | decisionLog | window | recheckCondition.
Write to changes/build-support-qa-mvp/reviews/test-critic-pass1.md, then run `agents report`. The report file is the truth.

CRITICAL FORMAT (prior attempt voided — review-verdict could not parse the table):
- Do NOT put literal pipe characters "|" inside ANY table cell. They break the markdown table and void the report. Reword grep alternations WITHOUT pipes (e.g. write "grep for setattr, unittest, MagicMock, patch" — never "setattr\|unittest\|..."). If you must show a pipe, write the word "pipe" or use a code span outside the table.
- The check table header MUST be exactly: | # | Subject | Req | State | Result |
- Every Result cell: starts with pass or fail, then the finding ID; keep it free of literal pipes.
- End with a STANDALONE line: `verdict: PASS` (or DEGRADE / BLOCK). It must equal the verdict computed from the rows (all required pass + no optional finding = PASS).
- Keep the same audit judgments; only fix the formatting so review-verdict.mjs can parse the table.

ROW-ID FORMAT (prior attempt voided): review-verdict.mjs ONLY accepts row IDs matching C|S|T|W|A<n>. Your numeric IDs "1,2,3,4,5,6" are rejected. Label the six check rows A1, A2, A3, A4, A5, A6 (A1 scenario coverage, A2 real dependencies, A3 UI contract, A4 live RED, A5 redCommit/manifest, A6 optional ergonomics). Table header exactly: | # | Subject | Req | State | Result |. No literal pipe characters inside any cell. End with a standalone `verdict: PASS` line (all required pass, no optional finding). Keep your audit judgments; only fix the row IDs and formatting.
