# 0002. Cloudflare Containers + D1 hosting

Date: 2026-12-16
Amended: 2026-12-24 (D027) — keep-warm/pre-warm crons removed; container wakes on demand. Amended: 2026-12-24 (D028) — instance standard-4 → standard-1.

## Context

The MVP is a Python/FastAPI RAG service + a React UI, built in a 6–7 h budget,
capped at ≤$75/month (D008), needing durable per-agent sessions, a nightly corpus
index refresh, and low idle cost. The corpus index (FTS5 + 2353×1024 bge-m3
vectors) is ~tens of MB and must load fast at boot.

## Decision

Host on **Cloudflare Containers** (Durable Object Container API, `standard-4`
instance) behind a Worker, with the React UI as **Workers Static Assets** and
**D1** for sessions/turns/traces/feedback/events (D013, D016). The container disk
is ephemeral, so the search index is **baked into the image** (rebuilt in-build
from the committed corpus + embeddings cache); a nightly GitHub Actions job
re-crawls (best-effort) → snapshot fallback → redeploys to keep it ≤24 h fresh.
Runtime secrets reach the container as env at start; a keep-warm cron holds it
hot during business hours and it scales to zero outside them.

Rejected alternatives: always-on PaaS (Fly.io/Railway — idle cost against the
$75 cap), plain Cloudflare Workers (no Python container runtime), a manual VPS
(ops burden outside the budget).

## Consequences

- Scale-to-zero keeps idle cost near zero; the cost estimate is ~$40.89/month at
  1,000 queries/day on `standard-4` (within the cap).
- Cold start ~5–9 s after idle; the keep-warm/pre-warm crons mitigate it in
  business hours (R6.S2 met).
- Index freshness depends on the nightly rebuild; the live crawl is best-effort
  behind the Cloudflare bot check (snapshot fallback, A7).
- The container instance caps at 4 vCPU (account maximum). This exposes the
  upstream-bound warm-latency gap at sustained 2 rps — see [ADR 0003](0003-r5s5-warm-latency-gap.md).
- Single-worker uvicorn keeps the global rate limiter correct (R6.S1) but is
  GIL-bound; horizontal scale would need a shared limiter.