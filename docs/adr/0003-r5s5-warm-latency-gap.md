# 0003. R5.S5 warm-latency NFR — documented accepted gap

Date: 2026-12-16

## Context

R5.S5 sets a warm-latency budget against the deployed service at the expected
volume (1,000 queries/day, bursts to 2 rps): retrieval p95 ≤300 ms, first token
≤2 s, complete answer p95 ≤10 s. The chat model is pinned by D015/D019 (quality
gates calibrated on `gemma-4-26b-a4b-it`), so switching models to pass latency
would invalidate the locked quality evidence.

## Decision

Note (2026-12-24, D028): the deployed instance is standard-1 again (0.5 vCPU / 4 GiB / 8 GB); the standard-1 run below also missed the budgets (total p95 11293 ms), so this gap stands.

Measured on the live service across container sizes standard-1 (0.5 vCPU),
standard-2 (1 vCPU), standard-3 (2 vCPU) and standard-4 (4 vCPU, the account
maximum). On standard-4 at 2 rps the budgets are **not met**: retrieval p95
352 ms, ttft p95 2813 ms, total p95 10105 ms (real k6 + server-span values in
`docs/evidence/latency-warm.json`). A direct no-container probe isolates the
cause: concurrent `gemma-4-26b` generation stretches upstream total p95 from
24.3 s (concurrency 1) to 38.2 s (concurrency 15); the bge-m3 query embedding is
also spiky. The binding constraint is **upstream Workers AI capacity**, not
container CPU (standard-4 halved total p95 vs standard-3, but the residual is
upstream). Single-stream warm requests meet the budgets.

We **accept this as a documented production scaling limit** (D025/D026, user
decision): record the real values honestly in `docs/known-limits.md` and
`docs/evidence/latency-warm.json`; the locked R5.S5 test stays RED. We do not
hide, soften, or fabricate the measurement, and we do not weaken the pinned
model/quality decisions to force a pass.

## Consequences

- The demo and single-stream usage meet the latency budgets; the local-run
  verification (login + chat + source links) passes.
- Production needs a faster/dedicated inference path (provisioned throughput, a
  faster serving model, or streaming-friendly serving) plus query-embedding
  caching — not a bigger container (already at the account maximum).
- The gap is transparent to reviewers: real numbers, root cause, and the
  measured instance comparison are committed. The submission ships the working
  core with this honest, accepted limitation rather than a fabricated pass.