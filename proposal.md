# TaxDome Help Q&A — proposal

An internal question-answering service for the TaxDome Support team, grounded in
the public help center at help.taxdome.com. Deployed demo, runnable verification,
and a rebuildable corpus — everything a reviewer needs is in this repository.

## Audience and problem

The audience is the **Support team** (v1 scope; CS/Sales/Onboarding are roadmap).
Support agents answer ticket-shaped questions about a large, constantly changing
product: payments, permissions, tax setup, integrations, how-to workflows. The
help center holds the answers, but finding the right article under ticket pressure
is slow, and a wrong or outdated answer reaches a client. The problem: give an
agent a fast, trustworthy answer **with a link to the source article**, and an
honest "I don't know" when the corpus does not cover the question — never a
confident hallucination.

## What we built

A single-pass hybrid RAG service: Python FastAPI backend in a Cloudflare
Container, React + assistant-ui chat frontend served as Workers Static Assets,
Cloudflare D1 for durable state, Workers AI for generation and embeddings.

Corpus: 694 public help-center pages, chunked on headings into 2,353 passages,
embedded with bge-m3 (1024d). Retrieval = SQLite FTS5 BM25 + in-memory cosine,
fused with RRF (top 5, ≤2 per article). A calibrated relevance gate abstains
before generation when the best match is too weak. A guardian validates every
citation URL against the retrieved set (hallucinated links are stripped) and
forces an advisory or abstention on payments/permissions/tax topics. Questions
are PII-sanitized before any LLM call, before logging, and before retrieval.
Answers stream over SSE (sources → tokens → done), ≤600 output tokens.

Resilience: per-upstream circuit breakers, a runtime fallback chat model, an
injection detector that refuses with `reason=injection_detected`, a monthly
spend cap read from D1 (integer micro-USD), and load limits (2 rps, 20 in-flight)
returning 429 + Retry-After. Sessions are server-side (≤50 turns, 7-day idle
TTL), agent-scoped, with per-turn traces and stage spans, thumbs-down feedback,
analytics export, and 30-day retention.

## Functional requirements (FR) — each with a runnable check

| FR | Behavior | Verified by |
|----|----------|-------------|
| FR1 | Grounded answer + validated citations from the corpus | locked R5.S1/S3, `tests/backend/test_pipeline.py`, `test_guardian.py` |
| FR2 | Abstain on out-of-corpus questions (no LLM call) | locked R5.S1, eval abstention gate ≥9/10 |
| FR3 | Payments/permissions/tax: ≥1 valid citation + advisory, else abstain | locked R5.S3, labelled differential tests |
| FR4 | Multi-turn sessions, agent-scoped reads, caps with distinct 422 codes | locked R4.S1–S3 |
| FR5 | PII redaction before egress/logging; no raw question in stdout | locked R5.S4, labelled PII corpus |
| FR6 | JWT login, generic 401, login rate limit, secret fail-fast | locked R3.S1–S3 |
| FR7 | Injection refusal + prompt isolation, no system-prompt leak | locked R12.S2, labelled probe set |
| FR8 | Breakers, pre-token fallback, spend cap 503 at 100% | locked R12.S1/S3, R5.S6 |
| FR9 | Per-turn trace/spans, feedback, analytics export, 30-day retention | locked R7.S1–S3 |
| FR10 | Nightly index refresh + redeploy; anomaly guard refuses degraded swaps | locked R2.S1/S2 |
| FR11 | Corpus rebuildable from the ingestion script alone (committed snapshot) | locked R1.S1–S3, differential vs committed manifest |
| FR12 | Chat UI: login, streaming answer, sources, feedback, new session | locked R8.S1–S3 (Playwright) |

## Non-functional requirements (NFR) — numbers and verification

| NFR | Target | How verified |
|-----|--------|--------------|
| Load | ≤1,000 queries/day; ≤20 in-flight; ≤2 rps bursts → 429 | local locked tests + k6 `scripts/load.js` against the deployed URL |
| Latency (warm) | retrieval p95 ≤300 ms; first token ≤2 s; answer p95 ≤10 s | k6 + per-turn spans on the deployed service (`docs/evidence/latency-warm.json`) |
| Cold start | /health 200 within 60 s of sleep | CF dashboard / `wrangler tail` timestamps (`docs/evidence/cold-start.json`); local image boots in ~1 s |
| Availability | on-demand container: scale to zero after 10 min idle, cold start ~1.6–9 s (≤60 s) | `deploy/wrangler.jsonc` has only the 03:15 retention cron (D027); `docs/evidence/cold-start.json` |
| Cost | ≤$75/month at 1,000 queries/day | `scripts/cost_estimate.py` → **$17.63** (Workers Paid $5 + container $11.13 + Workers AI $1.50 + D1 $0); standard-1 instance (D028), idle demo cost removed by D027 |
| Freshness | nightly 03:00 UTC rebuild + redeploy ≤15 min; staleness ≤24 h | `.github/workflows/nightly.yml` + run evidence |
| Privacy | native Workers AI ZDR/no-training; PII sanitized before egress | architecture (D015) + sanitizer tests |
| Retention | 30-day DELETE on all six tables | nightly Worker cron + local evidence `docs/evidence/retention.json` |

Deployed-service NFRs (latency, cold start, nightly run, idempotent deploy) are
measured against the live URL and recorded as evidence JSONs; the locked suite
asserts those artifacts plus live probes. They are gathered after the manual
deploy — never estimated.

## How we know it worked

1. **Locked behavioral suite.** Tests were written and locked before the
   implementation (red-before-green, gate logs in
   `changes/build-support-qa-mvp/reviews/`). Every scenario R1–R12 maps to a
   locked test; the lock file pins the oracle so implementation cannot bend it.
2. **Eval gates (runnable, genuine).** `python -m eval.run` runs 60 gold
   questions (50 in-corpus + 10 out) against the live pipeline with a fixed
   judge (glm-5.3, pinned rubric). Recorded run: acceptable **0.88** (gate
   ≥0.85), citation precision **0.90** (gate ≥0.90, denominator 50), abstention
   **10/10** (gate ≥9/10), advisory coverage **1.0** on all 30 sensitive
   questions. Exit 0 iff all gates hold. The abstention threshold (0.6005) was
   calibrated on a separate human-labelled split, disjoint from the gold set.
3. **Differential tests vs human-labelled ground truth** for the heuristic
   guards: PII strings, URL variants, sensitive questions, injection probes.
4. **Evidence artifacts** in `docs/evidence/` (eval report + per-question
   details, retention before/after, live-crawl challenge fallback) and the
   post-deploy CF-observed JSONs.
5. **Quality-switch probe:** the fallback chat model gpt-oss-120b scored 0.78
   acceptable vs the primary's 0.88 — the switch did not improve quality, so
   the primary stays. Recorded honestly (exit 1), not hidden.

## Rollout and handoff

Rollout is repo-driven: one-time setup (D1 database, secrets) then
`bash scripts/deploy.sh` — idempotent, no manual UI steps. Every push to master
redeploys via `.github/workflows/deploy.yml`; the nightly workflow refreshes the
index at 03:00 UTC. Reviewers receive the demo password **by email** (never in
the repo) and log in at the public URL; logs are visible via `wrangler tail`.

Handoff = this repository: `docs/service.md` (architecture + API),
`docs/runbook.md` (rebuild → eval → redeploy, exact commands),
`docs/known-limits.md` (cuts and production gaps), `docs/agent-prompts.md`
(how AI agents were used), the decision log, and the full commit history.
Account/key/billing ownership after handoff is out of scope for the test task.

## Risks, assumptions, open questions

**Risk:** free-plan model quality drifts → eval gates catch it; the
quality-switch path is tested and documented. **Risk:** the live crawl hits the
Cloudflare bot challenge → snapshot fallback keeps the index rebuildable and
alerts (recorded evidence). **Risk:** cold container adds ~1.6–9 s to the first
request after idle (≤60 s NFR met; warm-latency gap is D025/D026). **Risk:** heuristic guards
miss novel phrasings → named limits with labelled differential tests, not
silent confidence. **Risk:** spend under-count during a D1 outage → bounded
staleness is a named limit; the cap is a budget guard, not billing.

**Assumption:** volume ≈1,000 queries/day, business hours Mon–Fri 08:00–20:00
UTC, English-only corpus, Support-only audience (full register:
`assumptions.md`, A-01…A-11, each with rationale and verification). The cost
estimate's awake-hours and token assumptions are listed in
`scripts/cost_estimate.py` and checkable against the usage dashboard.

**Open question:** production identity (SSO/RBAC) beyond the shared-password
demo JWT. **Open question:** horizontal scale — rate limits are per-instance;
multi-instance needs a shared limiter. **Open question:** incremental/webhook
ingestion vs the nightly full rebuild. **Open question:** non-English locales
and other audiences (CS/Sales/Onboarding) — roadmap, not v1.