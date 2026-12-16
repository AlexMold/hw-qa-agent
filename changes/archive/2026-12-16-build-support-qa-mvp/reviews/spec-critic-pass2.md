# Spec critic pass 2 (recheck) — build-support-qa-mvp

change: build-support-qa-mvp | pass: 2 (recheck) | reviewer: spec-critic (fresh context) | date: 2026-12-15
scope: ONLY pass-1 findings F1–F20, F24, F25 against the revised artifacts. F21–F23 are user-gate guess scenarios (R1.S3, R4.S2, R4.S3); this pass does not settle them. No new requirements-class finding is raised; one fix-introduced wording conflict is noted under F15.
aggregate: **DEGRADE** — all 9 BLOCK findings (F1–F8, F10) resolved. F18 and F25 are not fully resolved (path/wording residuals). F15 resolved with a wording note.
Evidence paths are relative to the repo root. `spec.md` lines refer to `changes/build-support-qa-mvp/specs/<capability>/spec.md`; `tasks.md` and `proposal.md` refer to `changes/build-support-qa-mvp/` unless prefixed with `scaffold:` (= `changes/scaffold-support-qa/`).

## Recheck rows

| ID | Subject | Req | State | Result |
|---|---|---|---|---|
| A1 | unmeasurable tasks | all tasks | evaluated | resolved — F6, F16, F25 fixes verified; F25 residual is wording only (proposal.md:33) |
| A2 | dependency order | all tasks | evaluated | resolved — F4, F7, F8 fixes verified; lock sets now match semantic deps (tasks.md:66,69,72,75) |
| A3 | Testing Strategy gap | all tasks | evaluated | resolved — F10, F16: D1 target and NFR methods named (proposal.md:48; tasks.md:78) |
| A4 | vague acceptance | R1, R6, R9, R11 | evaluated | resolved — F6, F11, F25 fixes verified; F25 residual: proposal.md:33 "top 5–6" |
| A5 | decision conflict | D008, D012, D015 | evaluated | resolved — no active conflict; D008 historical price note under F25; D014 wording note under F15 |
| A6 | scope leak | all tasks | evaluated | not-resolved — F18: source path still unnamed (tasks.md:8; proposal.md:27,46) |
| A7 | refusal space | R1, R2, R5 | evaluated | resolved — F7, F12, F20: gate cosine basis + A7 class (tasks.md:30), URL rules + differential (tasks.md:35), ≤10% loss limit (tasks.md:16) |
| A8 | invariant gap | qa-service Invariants | evaluated | resolved — F2, F14: agentId exempt (spec.md qa-service:88), comments sanitized (qa-service:80); invariant 5 added (qa-service:91) |
| F1 | spans.created_at + FK/indexes | R7 | evaluated | resolved — scaffold:proposal.md:32 and proposal.md:44 give spans created_at, FKs, retention indexes; qa-service:76,84 retention selects by created_at |
| F2 | invariant 2 vs agentId stdout | R7 | evaluated | resolved — qa-service:88 scopes invariant to CLIENT PII and exempts pseudonymous agentId; qa-service:76 allows it in stdout |
| F3 | R4.S3 UI clause before UI task | R4 | evaluated | resolved — R4.S3 is API-only (qa-service:29-31); new-session control lives in R8.S2 (web-ui:10-12); checkpoint 4-6 locks the API set (tasks.md:69) |
| F4 | CF-observed locks before deploy | R2, R6 | evaluated | resolved — tasks.md:16,41 split local vs CF-observed; checkpoints 1-3/7-9 exclude R2.S2/R6.S2 (tasks.md:66,72); checkpoint 10-12 locks both (tasks.md:75) |
| F5 | SSE contract gap tasks 5↔9 | R5, R8 | evaluated | resolved — proposal.md:47 names POST /api/chat, event payloads (sources/token/abstention/error/done), public and authenticated routes |
| F6 | judge + precision denominator | R9 | evaluated | resolved — eval:12 names judge @cf/openai/gpt-oss-120b, pinned rubric, denominator 50, advisory gate 100%, spot check outside exit code |
| F7 | calibration set + score basis | R5 | evaluated | resolved — tasks.md:28-30: cosine basis, labelled split separate from gold, A7 limit class; eval/gold/calibration.jsonl in Files (tasks.md:29); qa-service:41; eval:8 |
| F8 | OpenAPI re-dump missing | R7, R8 | evaluated | resolved — tasks.md:44 re-dumps after final route change + regenerates types; contracts/openapi.json in Files + drift check (tasks.md:45); task 9 regenerates (tasks.md:48) |
| F9 | migration 0001 double ownership | R10 | evaluated | resolved — tasks.md:56 "scaffold owns 0001; add 0002+ only"; 0001 absent from task 11 Files (tasks.md:57); scaffold:tasks.md:16 owns it; proposal.md:44 agrees |
| F10 | D1 target + env contract | R4, R10 | evaluated | resolved — proposal.md:48 lists JWT_SECRET, DEMO_PASSWORD, CF_API_TOKEN, CF_ACCOUNT_ID, D1_DATABASE_ID, CHAT_MODEL, EMBED_MODEL + D1 test target; tasks.md:24 local wrangler d1 --local/miniflare |
| F11 | bucket burst + scope | R6 | evaluated | resolved — qa-service:64 global bucket, 2 rps, burst capacity 20, k6 ramp ≤2 rps holds 20 streams; tasks.md:39 agrees |
| F12 | URL canonicalization rules | R5 | evaluated | resolved — qa-service:38 names fragment/trailing-slash/scheme-host-case rules; invariant test covers variants (qa-service:89); A7 class (b) + URL-variant differential (tasks.md:35) |
| F13 | error paths + cap race + login abuse | R3, R4, R5 | evaluated | resolved — R5.S6 upstream/store fail-safe (qa-service:56-58); R4.S3 bounds + distinct 422 codes + atomic increment (qa-service:29-31); R3.S2 login 5/min/IP → 429 (qa-service:10-12) |
| F14 | feedback comment PII | R7 | evaluated | resolved — R7.S2 sanitizes comment before storage and logging (qa-service:80); tasks.md:33,44; comment_sanitized column (proposal.md:44) |
| F15 | session read scope | R4 | evaluated | resolved — agent-scoped read, cross-agent → 403 (qa-service:23); invariant 5 with guard + test (qa-service:91); tasks.md:24. Wording note below (fix-introduced) |
| F16 | NFR measurement methods | R2, R5, R6 | evaluated | resolved — tasks.md:41,78 name cold-start (CF dashboard/wrangler tail sleep→/health-200), CI duration (job log elapsed ≤15 min), k6 warm deployed; qa-service:53,69 name target and method |
| F17 | default model + switch path | R9 | evaluated | resolved — tasks.md:28 default CHAT_MODEL gemma-4-26b-a4b-it; proposal.md:48 switch path; eval:16 env switch, local restart / deployed redeploy |
| F18 | ingestion source path | R1 | evaluated | not-resolved — tasks.md:8 and proposal.md:27,46 still say "the local archive"; no artifact names the source path. See finding below |
| F19 | scaffold stub routes | R3 | evaluated | resolved — scaffold:spec.md:10-12 enumerates all four routes as 501 (not 404) with models; scaffold:tasks.md:8 lists them |
| F20 | ≤10% silent-loss limit | R2 | evaluated | resolved — tasks.md:16 records the A7 named limit (9% drop passes); task 12 puts A7 limits into docs/known-limits.md (tasks.md:61) |
| F24 | verify files without owner | all tasks | evaluated | resolved — every named file now in Files: tasks.md:29 (test_retrieval, test_pipeline, calibration.jsonl), :34 (test_guardian, test_sanitize), :45 (test_tracing, test_feedback, export_events.py, retention-cron.ts), :49 (App.test.tsx, chat.spec.ts), :62 (check-docs.sh), :40 (wrangler.jsonc crons, load.js) |
| F25 | wording/verify weaken checks | R1, R9, R10, R11 | evaluated | not-resolved (partial) — 6 of 8 items fixed; proposal.md:33 still says "top 5–6" against locked top 5. See finding below |

## Not-resolved findings

### F18 evaluated DEGRADE (not-resolved)
Task 1 names no source path for the corpus and the crawl script.
Where: tasks.md:8; proposal.md:27,46.
Condition: the implementer reads "the local archive" and cannot locate the 691-page snapshot from the repo alone. proposal.md:79 claims "ingestion source path named (F18)"; the artifact text does not contain a path. The destination (corpus/, ingest/), the rewrite path and the .context exclusion are named; only the source path is missing.
Fix: name the archive path that holds the snapshot and the crawl script in task 1.

### F25 evaluated DEGRADE (not-resolved, partial)
Six of the eight pass-1 items are fixed. One wording defect survives in the domain model.
Fixed: tasks.md:57 resolves the URL from wrangler output; tasks.md:15 greps the exact `0 3 * * *` schedule; tasks.md:53 relies on the runner exit code; corpus:8 says "committed manifest"; platform:23 names the ≤1500-word proxy; proposal.md:54-55 say "to confirm at gate"; tasks.md:56 uses D015 pricing including the fallback model.
Residual: proposal.md:33 (domain model, Retriever) still says "top 5–6". The locked count is top 5 (tasks.md:28,78). The proposal declares the domain model as the language source for code, tests and docs. The two counts disagree.
Fix: change "top 5–6" to "top 5" in proposal.md:33.
Note (not a blocker): docs/decision-log.md:12 (D008) still cites the D004 price $0.0016. The executable check now uses D015 pricing (tasks.md:56), and D013/D015 carry current estimates. Accept the D008 row as history, or add a one-line amendment.

## Wording note (fix-introduced, under resolved F15)

Invariant 5 makes session reads agent-scoped (qa-service:91). D014 still says "attribution, not authz" (docs/decision-log.md:18; proposal.md:30). The F15 fix introduced this wording conflict. The claim semantics stay correct: the name is self-declared, the JWT verifies the claim, and session ownership is a product rule on top.
Fix: align the D014 phrase with the session-ownership scope (wording only).

## Out of scope for this pass

F21 (R1.S3 exit code), F22 (R4.S2 query strategy), F23 (R4.S3 caps) stay at the human gate. The revised artifacts mark them "to confirm at gate" (corpus:16; proposal.md:54-55). This pass does not settle them.
