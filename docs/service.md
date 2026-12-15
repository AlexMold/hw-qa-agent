# Service overview

TaxDome Help Q&A is an internal question-answering service for the Support
team. It answers questions from the public help center (help.taxdome.com)
with grounded citations, abstains when the corpus does not cover a question,
and records a trace for every turn.

## Architecture

```
Browser (React + assistant-ui chat)
   |  HTTPS
Cloudflare Worker (deploy/worker.ts)
   |-- /, static files -----> Workers Static Assets (web/dist)
   |-- /api/*, /health -----> Durable Object "singleton" (QaContainer)
   |                            └── Cloudflare Container (deploy/Dockerfile)
   |                                  FastAPI app (backend/src/taxdome_qa)
   |                                    |-- retrieval: FTS5 + vectors.npy (baked index)
   |                                    |-- Workers AI REST: chat + embeddings
   |                                    └── D1 REST: sessions/turns/traces/spans/
   |                                                  feedback/query_events
   └── scheduled: keep-warm /health ping (business hours) + nightly retention DELETE
```

- **One container instance** (a single named Durable Object) keeps the
  in-process load limits (2 rps token bucket, 20 in-flight semaphore) global.
- **D1** is the durable state (container disk is ephemeral). The backend talks
  to D1 over the REST query API; tests use a real local SQLite file created
  from the same schema (`deploy/migrations/0001_init.sql`).
- **Index baked into the image**: the Docker build runs
  `python -m ingest --source=snapshot`, rebuilding FTS5 + vectors from the
  committed corpus and embeddings cache — offline, deterministic.
- **Keep-warm**: cron pings `/health` Mon–Fri 08:00–20:00 UTC every 5 min plus
  a 07:55 pre-warm; the container idle timeout is 10 min, so it scales to zero
  outside business hours. A 03:15 UTC cron runs the 30-day retention DELETE.

## API surface

Contract truth: `contracts/openapi.json` (FastAPI-generated, committed);
frontend types are generated from it (`openapi-typescript`), CI gates drift.

| Route | Auth | Behavior |
|-------|------|----------|
| `GET /health` | public | `{"status":"ok"}` |
| `POST /api/auth/login` | public | `{password, agent_name}` → HS256 JWT (≤24 h, pinned iss/aud, agentId claim); generic 401; 5/min/IP login rate limit → 429 |
| `POST /api/chat` | Bearer | `{session_id?, question}` → SSE stream; caps: question ≤2000 chars, ≤50 turns/session, 7-day idle TTL (distinct 422 codes); over load → 429 + Retry-After; spend cap reached → 503 |
| `GET /api/sessions/{id}` | Bearer | owner-scoped reload (cross-agent → 403, missing → 404) |
| `POST /api/feedback` | Bearer | thumbs-down + comment (sanitized), owner-scoped |

SSE events (`POST /api/chat`): `sources {"urls":[…]}` right after retrieval →
`token {"text"}` → `done` (session_id, turn_id, answer, citations, abstained,
trace_id, cost). `abstention {"reason"}` instead of tokens when the gate
refuses (`reason=injection_detected` for detected injections). `error {"code"}`
on upstream failure; a post-`done` store failure still delivers the answer
(stdout trace is authoritative, D1 write is best-effort).

Runtime env: `JWT_SECRET` (≥32, fail-fast), `DEMO_PASSWORD`, `CF_API_TOKEN`,
`CF_ACCOUNT_ID`, `D1_DATABASE_ID`, `CHAT_MODEL`, `CHAT_FALLBACK_MODEL`,
`EMBEDDING_MODEL`, `INDEX_DIR`, `WEB_DIST`, `ABSTENTION_THRESHOLD`.
Test seams: `D1_LOCAL_PATH` (SQLite instead of D1 REST), `WORKERS_AI_BASE_URL`.

## Pipeline (one pass, traced stages)

sanitize → retrieve (hybrid BM25 + cosine + RRF, top 5, ≤2/article) →
abstention gate (top cosine vs calibrated threshold 0.6005) → answer
(Workers AI, ≤600 output tokens; pre-token primary failure → fallback once) →
guardian (citation URLs canonicalized and validated against the retrieved set;
payments/permissions/tax need ≥1 valid citation + advisory, else abstain) →
store (turn + trace + spans + query_event; cost in integer micro-USD).

Per-upstream circuit breakers (chat, embeddings, D1): OPEN on 5 consecutive
failures or >50% errors over ≥10 requests/30 s (429 excluded — it triggers the
fallback, not the breaker); 30 s cooldown → lazy HALF_OPEN probe.

## Corpus and index

- Committed snapshot: 694 markdown pages under `corpus/`, ground-truth
  `corpus/manifest.json` (per-chunk sha256), embeddings cache
  `corpus/embeddings.npy` (bge-m3, 1024d).
- `python -m ingest --source=snapshot` rebuilds `corpus/index/`
  (`fts5.db`, `vectors.npy`, `manifest.json`) offline; the differential test
  asserts chunk count + per-chunk sha256 match the committed manifest.
- `python -m ingest --source=live` crawls help.taxdome.com with Playwright
  (en locale, client-help subdomain excluded); on a bot challenge it exits
  non-zero without touching the snapshot and CI falls back to snapshot.
- Blue/green swap with an anomaly guard: refuses a rebuild whose non-empty
  article count drops below 90% of the previous manifest.
- Nightly CI (03:00 UTC) rebuilds and redeploys; staleness ≤24 h.

## Models (Workers AI, native ZDR / no-training)

| Role | Model | Notes |
|------|-------|-------|
| Chat primary | `@cf/google/gemma-4-26b-a4b-it` | free-plan, 300 rpm; eval acceptable 0.88 |
| Chat runtime fallback | `@cf/zai-org/glm-4.7-flash` | free-plan; tried once on pre-token primary failure |
| Chat quality switch | `@cf/openai/gpt-oss-120b` | eval-only probe; scored 0.78 — primary kept |
| Embeddings | `@cf/baai/bge-m3` | 1024d, $0.012/M tokens |
| Eval judge | `@cf/zai-org/glm-5.3` | fixed, pinned rubric; ~$0.34/60-question run |

## Verification entry points

- Locked behavioral suite: `sh tests/run-locked.sh` (oracle pinned in
  `changes/build-support-qa-mvp/test-lock.json`).
- Eval: `python -m eval.run --local` (in-process, live Workers AI) or
  `--base-url URL` (deployed service); gates ≥85% acceptable, ≥90% citation
  precision (denominator 50), ≥9/10 abstention, 100% advisory on sensitive.
- Gates: `bash scripts/gates.sh` (11 gates + negative smokes, <60 s).
- Cost: `python scripts/cost_estimate.py` (≤$75 cap).
- Load: `k6 run -e BASE_URL=… -e TOKEN=… scripts/load.js`.