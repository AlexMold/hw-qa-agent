# Build stop 2 — Checkpoint 2 (tasks 4, 5, 6)

Status: **CP2_COMPLETE** — locked CP2 gate GREEN + committed, no blockers, no Discovered Tasks.
Implementer: fresh strong child (qwen4-max). Date: 2026-12-15.

## Tasks done

- **Task 4 (risk:high) PII sanitizer** — `backend/src/taxdome_qa/rag/sanitize.py`:
  deterministic regex (email/phone/card/account/tax-id) + name dictionary →
  `[CLIENT_NAME]`/`[EMAIL]`/`[PHONE]`/`[CARD_NUMBER]`/`[ACCOUNT_ID]`/`[TAX_ID]`;
  `PIIFilter` on log handlers (I2 defense in depth; questions are never logged raw).
  Shipped BEFORE consumers (commit ea29824 precedes 51cb6a0/e2c440c). The same
  `sanitize()` is the entry point for feedback comments (route wiring = task 11).
- **Task 5 Sessions + D1 store adapter** — `store/d1.py` implements
  SessionStore/TraceStore/FeedbackStore/EventStore: local SQLite seam
  (`D1_LOCAL_PATH`, real DB from `0001_init.sql`) + production D1 REST query path.
  Atomic cap-checked increment in ONE `UPDATE ... WHERE turn_count < 50 AND
  julianday(last_active_at) >= now-7` (race at 49 → exactly one winner);
  distinct 422 codes `session_full`/`session_expired`/`invalid_question`;
  agent-scoped `GET /api/sessions/{id}` (cross-agent → 403, I5); history window
  last 6 turns trimmed oldest-first to ≤1500 cl100k tokens (tiktoken);
  retrieval query = current + previous SANITIZED question.
- **Task 6 Retrieval + Workers AI + pipeline** — `retrieval/hybrid.py` (FTS5 BM25 +
  bge-m3 cosine + RRF k=60, top 5, ≤2/article; `top_cosine` = whole-index max,
  absolute relevance not RRF rank); `llm/workers_ai.py` (Embedder + streaming
  ChatModel, env-only token); `rag/pipeline.py` (sanitize→retrieve→cosine gate→
  answer ≤600 cl100k tokens→SSE sources/token/abstention/error/done; pre-first-token
  primary failure → fallback ONCE; post-start failure or fallback failure → error,
  NO partial Turn; post-done store failure → answer delivered, stdout JSON trace
  authoritative, post-done error event, best-effort retry). Chat route wires caps,
  sanitize, history, JWT-only agent scope (I1: client-supplied agent_id ignored).

Task checkboxes and the checkpoint box left UNMARKED (Coordinator only).

## TDD evidence (red@ → GREEN)

- `red@5618eca` (ancestor of gates@, verified `git merge-base --is-ancestor`):
  CP2 locked gate on stub state → **17/17 FAILED** (501 stubs), EXIT=1 — pasted in
  `reviews/gates-checkpoint-2.log` line 1.
- `gates@fd00876`: CP2 locked gate → **17 passed**, EXIT=0
  (R5.S4, R4.S1–S3, R5.S1/S2/S6, I1/I2/I3/I5 faces).
- `gates@fd00876`: full serial CP1+CP2 (`test_ingest, test_auth, test_sanitize,
  test_sessions, test_pipeline`) → **27 passed**, EXIT=0 — no CP1 regression.
- `gates@fd00876`: `bash scripts/gates.sh` → **11 gates + negative smokes in 9s**, EXIT=0.
- `gates@fd00876`: `anti-slop .` → EXIT=0 (report-only rows below).
- Changed source is exercised by the locked suite through the real boundaries:
  sanitizer at mock-Workers-AI egress + real SQLite turn rows + capfd stdout;
  store/caps/history through real HTTP + real SQLite; retrieval against the REAL
  rebuilt index; pipeline SSE/fallback/store-failure via real SQL triggers.

## Live smoke (env token only, per child-env policy)

CF_API_TOKEN/CLOUDFLARE_API_TOKEN + CF_ACCOUNT_ID present in env; no wrangler/OAuth
used. Real REST: bge-m3 embed → 1024d ✓; `@cf/google/gemma-4-26b-a4b-it` and
`@cf/zai-org/glm-4.7-flash` chat → content "OK" ✓. Finding fixed in fd00876: real
models stream OpenAI-compatible chunks (`choices[].delta.content`), not the mock's
`{"response":...}`; adapter now parses both (locked mock contract unchanged).

## Files changed (commits d69acee..fd00876)

- d69acee reviews: CP2 red log + prompt/route retention
- ea29824 task 4: `rag/sanitize.py`, `backend/tests/test_sanitize.py`
- 51cb6a0 task 5: `ports.py`, `store/d1.py`, `api/__init__.py` (GET sessions),
  `main.py` (store wiring), `backend/tests/test_sessions.py`, tiktoken dep
  (`backend/pyproject.toml`, `backend/uv.lock`)
- e2c440c task 6: `llm/workers_ai.py`, `retrieval/hybrid.py`, `rag/pipeline.py`,
  `ports.py` (TurnStore), `api/__init__.py` (chat SSE), `main.py` (pipeline wiring +
  log filter), `backend/tests/test_retrieval.py`, `backend/tests/test_pipeline.py`,
  `backend/tests/test_smoke.py` (chat no longer 501; feedback still 501)
- f628012 contracts: `contracts/openapi.json` re-dumped + `web/src/api/generated/schema.ts`
  regenerated (drift gate ok); `gitleaks.toml` CP2 gate-log allowlist
- fd00876 fix(llm): OpenAI-compatible chunk parsing (live-smoke finding)

No lockedFiles path touched; test-lock.json untouched; `.context` never staged
(checked before every commit); no specs/ or decision-log edits.

## Caveats / named limits (report-only, not blockers)

1. Sanitizer = regex + dictionary, NOT NER (A7, task 4): lowercase/novel/single-token
   names may pass. Differential unit test vs labelled strings committed.
2. Abstention threshold = configured `ABSTENTION_THRESHOLD`, provisional default 0.35
   (assumption, not measurement). Calibration on `eval/gold/calibration.jsonl`
   (labelled split separate from gold) lands with task 10 per the CP2 prompt;
   `shortcut:` comment in `rag/pipeline.py`.
3. Reasoning models spend `max_tokens` on `reasoning_content` before `content`
   (observed live: 10-token budget → empty answer). Adapter yields answer content
   only; the 600-token cap may truncate heavy-reasoning answers — quality/latency
   measured at eval (task 10), model pick per D015.
4. Cost estimate = D015 free-plan pricing (chat $0 in allocation, bge-m3 $0.012/M →
   INTEGER micro-USD, D024); `shortcut:` comment, update if eval picks a paid model.
5. tiktoken cl100k BPE downloads once on first use (cached afterwards); a reviewer
   needs network once, same as `uv sync`. Locked gate ran with warm cache.
6. gitleaks: CP2 gate log pastes test JWTs signed with the COMMITTED public test
   secret (harness.py) — allowlisted by path, same pattern as CP1's gate log.
7. GET sessions lives in `api/__init__.py` (codebase single-router convention), not
   a separate `api/sessions.py` as sketched in tasks.md Files.
8. `ports.py` evolved from scaffold stubs: Chunk/SearchResult dataclasses,
   `ChatModel.stream`, SessionStore cap methods, composite TurnStore. Unlocked file;
   import-linter layers contract still kept (1 kept, 0 broken).
9. anti-slop report-only rows (EXIT=0): ports.py `function_clone_cluster` (Protocol
   stubs by design), pipeline.py `global_statement`/`empty_except`/`noqa BLE001`
   (tokenizer singleton + best-effort D1 resilience boundaries), sanitize.py one
   `noqa BLE001` (log filter must not break logging).
10. Feedback route stays 501 until task 11; query_events/spans writes land with
    tasks 8/11 (ports + store methods already implemented).

## Discovered Tasks

None.

children closed: n/a (no subagents spawned)
