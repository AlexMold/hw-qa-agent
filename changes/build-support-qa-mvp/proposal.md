# Build the TaxDome Help Q&A MVP for Support

Approved: 2026-12-15

## Goal
Ship a deployed, multi-turn RAG chat service that answers Support-team questions from the public help.taxdome.com corpus with grounded citations, abstention, topic guards, per-agent/session tracing and a runnable 60-question eval — on Cloudflare Containers + D1, within 6–7 h and ≤$75/mo.

## Non-goals
- No CS / Sales / Onboarding audience (D002), no non-English locales (Q11) → roadmap.
- No client-facing prose drafts (Q8: internal short answer + steps + links).
- No analytics dashboard (Q12: log + CLI export only), no SSO (D014: shared-password JWT).
- No autonomous multi-agent loops; the pipeline is one pass (Retriever → Gate → Answerer → Guardian).
- No production handoff / billing ownership (D007), no incremental webhook ingestion (Q6: nightly CI rebuild).
- No UI polish (brief does not grade it); assistant-ui defaults.

## Clarifications
| Category | Status | Source | Note |
|---|---|---|---|
| scope | clear | user | Support only, English, MVP 6–7 h, all acceptance criteria met (D002, Q11). |
| behavior | clear | user | Multi-turn small sessions (D016); grounded answer + steps + citations; abstention; payments/permissions/tax guard; tracing per agent/session. |
| data | clear | D013 | D1 durable state (sessions/turns/traces/spans/feedback/query_events); bge-m3 1024d index baked into image; committed corpus snapshot + embeddings cache. |
| interface | clear | D018 | OpenAPI 3.1 FastAPI-generated; `openapi-typescript` + `openapi-fetch` codegen; SSE streaming; assistant-ui `useExternalStoreRuntime`. |
| errors | clear | code | Abstention below relevance threshold; 429 + Retry-After over limits; generic 401; citation validation strips hallucinated URLs; guard forces abstention when no valid citation. |
| non-functional | clear | user | ≤20 in-flight / ≤2 rps burst (Q1); TTFT ≤2 s, total p95 ≤10 s, retrieval p95 ≤300 ms (Q7); cold start ≤60 s (Q10); ≤$75/mo (D008). |
| integrations | clear | D015 | Workers AI (chat free-plan model + bge-m3 embeddings), D1 REST, Cloudflare Containers, Playwright live crawl. |
| terminology | clear | user | Domain model named below (ubiquitous language for code, tests, docs). |

## Context
Requirements baseline Q1–Q13 + assumptions A-01..A-11 + decisions D001–D018. TaxDome confirmed (2026-12-10): public corpus only, English, streaming OK, daily content changes, no sitemap/export/API → two-mode ingestion mandatory (D011). Corpus already captured: 691 pages (~2.5 M chars) in the local archive; the ingestion script + snapshot must be committed so a reviewer rebuilds from the repo alone. Prior change `scaffold-support-qa` delivers the bootable skeleton, gates and OpenAPI contract. Deadline 2026-12-16 afternoon.

## Domain model (ubiquitous language)
**Actors** — `SupportAgent`: human user, JWT principal (`agentId` claim, self-declared name for attribution; single-tenant Support tool — session reads are owner-scoped as a product privacy rule (invariant 5), not a multi-tenant authz boundary).
**Conversation** — `Session`: server-side D1 conversation (id, agentId, created_at, last_active_at, turn_count; small caps). `Turn`: one question→answer exchange (seq, sanitized question, answer, trace_id). `Question`: raw user text (never logged raw). `SanitizedQuestion`: PII-redacted text (`[CLIENT_NAME]`, `[ACCOUNT_ID]`, …).
**Corpus** — `Article`: help-center page (url, title, category, locale=en, audience=support, sha256). `Chunk`: indexable passage (article_id, seq, text, heading_path, sha256, embedding[1024]). `IndexSnapshot`: versioned FTS5 table + vector matrix + manifest (chunk sha256 → vector), blue/green swap.
**Answer pipeline (single pass; stages are the traced "agents")** — `Retriever`: hybrid BM25(FTS5) + cosine(bge-m3) + RRF → `ScoredChunk[]` (top 5, ≤2 per article). `AbstentionGate`: pre-generation relevance threshold → `Abstention` or proceed. `Answerer`: Workers AI generation → `AnswerDraft`. `Guardian`: citation validation + topic guard → `Answer`. `Answer`: grounded text + steps + `Citation[]` + optional `Advisory`. `Citation`: validated URL → chunk/article. `Abstention`: polite refusal, no LLM call. `Advisory`: "not certain - verify in the article" line.
**Observability** — `Trace`: per turn (trace_id, session_id, agentId, outcome, total_ms, cost). `Span`: per stage (name, start_ms, duration_ms, attributes: scores/tokens/model/citations_ok, status). `QueryEvent`: analytics row (question_hash, topics, abstained, top_score, cited_urls, cost, latency_ms).
**Feedback** — `Feedback`: thumbs down + free text (trace_id, session_id, comment, created_at).
**Quality** — `GoldQuestion`: 60-item set (50 in-corpus + 10 out; id, question, reference_answer, expected_citations, topic, in_corpus). `EvalRun`: one execution (model, index_version, timestamp, metrics). `EvalResult`: per question (acceptable, citation_precision, abstained_correct, advisory_present, ttft, total_ms, cost).
**Platform** — `ContainerInstance`: Cloudflare Containers instance (ephemeral disk, image-baked index). `D1Database`: durable state. `DeployPipeline`: CI rebuild + `wrangler deploy` (idempotent, safe to run twice).
**Resilience** — `CircuitBreaker`: per-upstream state machine (CLOSED→OPEN→HALF_OPEN) guarding Workers AI chat/embeddings and D1. `Guardrail`: input/output bounds — prompt-injection resistance, per-request token cap, spend cap. `FallbackModel`: secondary chat model tried once on primary failure.

## Approach
Single-pass hybrid RAG (research-validated): FTS5 BM25 + bge-m3 cosine + RRF, pre-generation abstention gate, backend citation validation, deterministic payments/permissions/tax guard, PII sanitize before any LLM call and before logging, SSE streaming (sources event right after retrieval, then text tokens). Per-upstream circuit breakers + a runtime chat fallback model + guardrails (injection resistance, token/spend caps) wrap the pipeline. FastAPI backend in a Cloudflare Container; React + assistant-ui frontend served as Workers Static Assets; D1 for durable state via REST; Workers AI for chat + embeddings (native ZDR/no-training, 300 rpm). Index baked into the image; nightly CI rebuild + redeploy; cron keep-warm during business hours so TTFT ≤2 s. Eval = 60-question gold set, one-command CLI runner.
Rejected: external vector DB (index fits in-container); server-side multi-agent orchestration (one pass meets Q2/Q7); client-held history (user chose D1 sessions, D016); paid DeepSeek Flash on CF (20 rpm cuts Q1); OpenRouter (external vendor, contractual ZDR weaker than native).

## Data design
D1 tables (schema owned by scaffold `deploy/migrations/0001_init.sql`; MVP adds `0002+` only): `sessions`(id PK, agent_id, created_at, last_active_at, turn_count), `turns`(id PK, session_id FK→sessions, seq, question_sanitized, answer, trace_id, created_at), `traces`(trace_id PK, session_id FK, agent_id, outcome, total_ms, cost, created_at), `spans`(id PK, trace_id FK→traces, name, start_ms, duration_ms, attrs_json, status, created_at), `feedback`(id PK, trace_id FK, session_id FK, comment_sanitized, created_at), `query_events`(id PK, question_hash, topics, abstained, top_score, cited_urls, cost, latency_ms, created_at). Indexes on `created_at` (retention DELETE) and `session_id`/`trace_id` (lookups). Retention: nightly `DELETE WHERE created_at < now-30d` (Worker cron). Spend guardrail source = `SUM(query_events.cost)` month-to-date (no new table), bounded-staleness read ≤60 s, durable across instances (D020).
Index artifacts (baked into the image): `index/fts5.db`, `index/vectors.npy` (chunk_count×1024 float32 ≈5.7 MB), `index/manifest.json` (chunk sha256 → vector row, article metadata, page count). Embeddings cache committed so `--source=snapshot` rebuilds offline for unchanged chunks; changed/new chunks need Workers AI (documented).
Ingestion source: the corpus snapshot (691 markdown pages) and the Playwright crawl script (`ingest_playwright.mjs`) are copied into the repo (`corpus/` + `ingest/`), rewritten as Python; public help-center content only, no `.context/` material. The committed `corpus/` is the reviewer's rebuild source.
SSE contract (`POST /api/chat {session_id?, question}` → `text/event-stream`): events `sources` `{urls:[…]}`, `token` `{text}`, `abstention` `{reason}`, `error` `{code}`, `done` `{trace_id, cost, session_id}`. Fallback retry only BEFORE the first `token`; a post-`done` store failure emits `error` (stdout trace authoritative, D1 best-effort). Public routes: `GET /health`, `POST /api/auth/login`, static UI assets. Authenticated routes: `POST /api/chat`, `GET /api/sessions/{id}`, `POST /api/feedback`. The OpenAPI snapshot is re-dumped after the last route task and frontend types regenerated.
Runtime env contract: `JWT_SECRET` (≥32), `DEMO_PASSWORD`, `CF_API_TOKEN`, `CF_ACCOUNT_ID`, `D1_DATABASE_ID`, `CHAT_MODEL` (default `@cf/google/gemma-4-26b-a4b-it`), `CHAT_FALLBACK_MODEL` (default `@cf/zai-org/glm-4.7-flash`), `EMBED_MODEL` (`@cf/baai/bge-m3`), `JUDGE_MODEL` (`@cf/zai-org/glm-5.3`, eval-only). D1 test target: local `wrangler d1 execute --local` / miniflare D1 binding for integration tests; deployed D1 via REST. Model switch: env change + restart (local) or redeploy (deployed).

## Decisions
- Domain model named above → ubiquitous language for code, tests, docs (user requirement).
- Single-pass pipeline with stage spans, not autonomous agents → meets Q2/Q7 within budget; "per-agent tracing" = per-stage spans + agentId attribution.
- Index baked into image + nightly CI redeploy (not container cron) → ephemeral disk forbids in-container index refresh; redeploy is idempotent (brief ground rule).
- Follow-up retrieval query = current sanitized question + previous sanitized user question (concatenated) when history exists → cheap context for pronoun follow-ups, no extra LLM call (user, confirmed).
- Session caps: ≤50 turns/session, idle TTL 7 days, question ≤2000 chars, LLM history window last 6 turns ≤1500 tokens (cl100k_base) (user, confirmed).
- Resilience (D019): runtime chat fallback `glm-4.7-flash` (free, 300 rpm) tried once on primary failure; per-upstream circuit breakers (5 failures / >50% errors in 30 s → OPEN, 30 s cooldown → HALF_OPEN probe); guardrails = prompt-injection resistance + per-request ≤600 output tokens + spend cap (alert 80%, hard 100% → 503). Eval judge = GLM-5.3 (smarter, ~$0.34/60q run, paid but eval-only so rpm irrelevant).
- Spend/breaker specifics (D020): monthly ceiling from D1 `SUM(query_events.cost)` MTD (bounded staleness ≤60 s, durable); breaker counted failures = 5xx/timeout/connection (429 excluded → fallback retry), min sample ≥10/30 s, embeddings-OPEN → SSE error, lazy HALF_OPEN probe on next request; fallback retry only before first token; sanitizer ships before its consumers.
- Injection policy (user, R12.S2): explicit refusal via `abstention` SSE event reason=`injection_detected`, recorded in the Trace; pattern/heuristic detector (A7 named limit — novel injections may evade) + labelled probe set differential test.

## Pre-mortem
- fails because the free-plan model misses ≥85% acceptable answers (Q2) → task 10 eval gate R9.S2; named limit: quality fallback gpt-oss-120b (D015), reopen if <85% after prompt/guard tuning.
- fails because cold container blows TTFT ≤2 s (Q7) → task 9 keep-warm cron + pre-warm, R6.S2 / R5.S5.
- fails because live crawl hits Cloudflare 403 from CI (Q13) → task 1 snapshot mode R1.S1; named limit: live best-effort fallback R1.S3, documented gap.
- fails because 6–7 h budget overruns with plan-first ceremony → named limit: pre-commit ship fallback (D017) + lean tasks; cut matrix in task 14.
- fails because an upstream outage cascades into cost/latency runaway → task 8 circuit breakers + task 6 runtime fallback (R12.S1, R5.S6) and spend cap (R12.S3); D1 writes stay async off the critical path.

## Notes
API/UI change: `/tests` locks behavioral tests before `/build`. Checkpoints map to locked-test GREEN sets. `.context/` never quoted into any tracked artifact. All artifacts English; communication Russian. A-05 chunk count (1132 vs research 1389) and vector size (1536d→1024d bge-m3) resolved at first chunking — update A-05 with the measured number. assumptions.md "Known limits" cites D011 for the shared-credential limit; correct reference is D005/D014 (mechanical fix in scaffold).
## Annotations
- self-check A1: 14 tasks, each with Verify + ≤3 scenario acceptance — measurable.
- self-check A2: Depends forward (2→1; 3 indep; 4 indep; 5→3,4; 6→1,5; 7→6; 8→6; 9→6,8; 10→6,7,8,9; 11→5,6; 12→6,11; 13→9,11,12; 14→10,13) — OK; sanitizer (4) before consumers (5,6).
- self-check A3: Testing Strategy covers unit/integration/e2e/load/eval; every task has a test plan — OK.
- self-check A4: scenarios have observable THENs (HTTP status, SSE events, D1 rows, exit codes, p95 numbers) — OK.
- self-check A5: D012 "zero external dependencies" amended by D013 (D1 added for durable state on ephemeral disk); D004→D015, D005→D014 superseded — named, no silent divergence.
- self-check A6: tasks stay within backend/web/ingest/eval/deploy/docs — no off-change work.
- self-check A7: tasks 1 (HTML parser), 4 (PII sanitizer), 7 (URL/topic guard), 8 (injection) name limit classes + differential tests vs labelled ground truth — OK.
- self-check A8: 6 invariants named in Testing Strategy, each with a guard + a failing test — OK.
- named limit (budget): 14 tasks + 5 checkpoints + /tests lock + ship review vs 6–7 h continuous. Pre-commit ship fallback (D017) caps the ship loop; execution wall-clock is the real risk — flagged at the human gate.
- mechanical: A-05 chunk count (1132 vs 1389) + vector dim (1536→1024 bge-m3) resolved at first chunking; assumptions.md D011→D005/D014 typo fixed in scaffold.
- guess scenarios for the gate: R12.S2 (injection policy: answer-or-abstain vs explicit refusal). R1.S3/R4.S2/R4.S3/R5.S6 confirmed user in revision 3. Scaffold guesses R1.S1/R1.S2/R2.S1/R2.S2 shown at the gate.
- acceptance round: R1.S3, R4.S2, R5.S6 confirmed (source: user); R4.S3 corrected to 50 turns / 7-day TTL (source: user). Scaffold guesses R1.S1/R1.S2/R2.S1/R2.S2 shown at the gate.
- pass1: 25 findings, requirements (spec-critic BLOCK F1–F8,F10; DEGRADE F9,F11–F25).
- revision 1: BLOCK fixed — spans.created_at + FK/indexes (F1); invariant 2 scoped to CLIENT PII, agentId exempt (F2); R4.S3 UI clause removed + input bounds/atomic/distinct codes (F3,F13,F23); R2.S2/R6.S2 CF-observed locks moved to Checkpoint 10-12 (F4); SSE event schema + routes + env contract in Data design (F5,F10); fixed judge gpt-oss-120b + precision denominator 50 + advisory gate (F6); cosine-basis threshold + separate calibration split + A7 gate limit (F7); contract re-dump in task 8 (F8). DEGRADE fixed — migration ownership scaffold 0001 / MVP 0002+ (F9); burst 20 global + k6 ramp (F11); URL canonicalization A7 + differential (F12); error scenarios R5.S6 + login rate-limit + sanitized feedback (F13,F14); agent-scoped session read + invariant 5 (F15); NFR measurement methods (F16); default CHAT_MODEL + switch path (F17); ingestion source path named (F18); stub routes enumerated in scaffold (F19); ≤10% silent-loss A7 limit (F20); missing Files added (F24); verify wording/placeholder/grep/exit-code/page-proxy/pricing fixed (F25). Guesses F21/F22/F23 stay for the human gate. spec-lint PASS (34 scenarios).
- pass2: 3 findings, mechanical — spec-critic DEGRADE: all 9 BLOCK (F1–F8,F10) resolved; residuals F18 (source path), F25 ("top 5–6"→"top 5"), F15 (attribution vs owner-scoped wording) fixed inline. D008 price note accepted as history (cost_estimate uses D015).
- recheck: mechanical, no spawn (revision 2 changed only path naming + wording, no requirements). F21/F22/F23 (R1.S3, R4.S2, R4.S3) remain user-gate guesses. Loop converges; ready for the human gate.
- revision 3 (acceptance round): R1.S3, R4.S2, R5.S6 confirmed (source: user); R4.S3 corrected to 50 turns / 7-day TTL (source: user). recheck: mechanical, no spawn (counts + source tags only). MVP now 0 guess scenarios.
- revision 4 (plannotator feedback pn-5e4128, 3 comments): judge → GLM-5.3 (smarter, ~$0.34/run, eval-only); runtime chat fallback glm-4.7-flash added (R5.S6 rewritten); new R12 circuit breakers + guardrails (injection resistance, spend cap) + invariant 6; D019 logged; tasks 12→13 (new task 7 resilience), checkpoints 4→5. Requirements-class → pass3 recheck.
- pass3: 14 findings, requirements (spec-critic BLOCK F26–F30; DEGRADE F31–F39) on the new resilience surface + restructure.
- revision 5: BLOCK fixed — R5.S6 fallback only before first token + store-failure best-effort/stdout-authoritative (F26,F27); sanitizer moved to task 4 before consumers 5/6 (F28); R5.S5 lock deferred to Checkpoint 13-14 (F29); spend cap = D1 SUM(query_events.cost) MTD bounded-staleness, D020 aligns monthly (F30). DEGRADE fixed — breaker min sample ≥10 + 429 excluded (F31); embeddings-OPEN → SSE error (F32); ≤600-token cap in R5.S1 + test (F33); invariant 6 "retrieved context and session history" + injection A7 limit/probe set (F35); nemotron removed from eval task (F36); lazy probe carries trace (F37); proposal numbers refreshed to 14 tasks/5 checkpoints + R12.S2 guess (F38); R2.S2 workflow_dispatch fallback evidence (F39). F34 (R12.S2 injection policy) stays a user-gate guess. Requirements-class → pass4 recheck.
- pass4: pending spec critic (F26–F39 resolved?).
- pass4: 1 finding, mechanical — spec-critic PASS: F26–F33, F35–F39 resolved, no regression. F34 (R12.S2 injection policy) deferred to the user gate; R12.S2 wording aligned with invariant 6 ("and session history").
- recheck: mechanical, no spawn (revision 6 = wording alignment only). Loop converges. Remaining user-gate guess: R12.S2 (injection policy). Scaffold guesses R1.S1/R1.S2/R2.S1/R2.S2 await confirmation.
- revision 7 (acceptance): R12.S2 confirmed user — explicit refusal + reason code injection_detected (pattern/heuristic detector, A7 named limit + labelled probe set). recheck: mechanical, no spawn (user-confirmed acceptance rewrite + A7 note). MVP now 0 guess scenarios; loop converges.
