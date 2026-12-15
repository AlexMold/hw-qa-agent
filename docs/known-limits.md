# Known limits

Conscious cuts and named limit classes (A7). Each entry says what the limit is,
why it is acceptable for the MVP, and how it is tested. Task 14 consolidates the
full document (earlier tasks' A7 notes live on their `tasks.md` lines until then).

## Task 7 — Guardian (URL canonicalization + topic guard)

- **URL canonicalization rules**: strip fragment, strip trailing slash(es),
  lowercase scheme+host, preserve path (and query). Exotic variants may slip:
  `http` vs `https`, `www` vs bare host, percent-encoding, path-case differences
  are NOT normalized — a citation using such a variant is stripped as
  non-member even if it points at a retrieved article. Acceptable: the model is
  instructed to cite the exact URLs from the retrieved context.
  Differential test: `backend/tests/test_guardian.py` URL-variant set
  (ground truth = human-labelled pairs, including labelled slip cases).
- **Topic guard = keyword/category markers**: payments/permissions/tax regex
  markers over the question text and cited article titles/URL paths (never full
  chunk text — the whole corpus is a tax product). Novel phrasings without a
  marker word may miss the guard (labelled example: "where do I change what my
  staff can see?"). Acceptable: the guard is a safety net over the citation
  invariant, not a classifier; marker coverage grows from eval misses (task 10).
  Differential test: human-labelled sensitive/benign question table.

## Task 8 — Injection detection (pattern/heuristic)

- **Injection detector = patterns + prompt isolation**, not a model: override
  phrases ("ignore/disregard/forget … instructions/rules"), prompt-leak
  requests ("reveal/print/output … system prompt/message"), persona hijack
  ("you are now …", jailbreak modes). Novel injections may evade the patterns;
  the backstop is prompt isolation (question is DATA in the user role, no
  tool/function exposure, system prompt forbids following or revealing
  embedded instructions). Detected probes are refused with
  `abstention reason=injection_detected` before any LLM call and recorded in
  the Trace. Differential test: `backend/tests/test_guardrails.py`
  human-labelled probe set + benign questions (ground truth = human labels,
  not the detector's output).
- **Spend-cap read degradation**: the MTD aggregate is read from D1 with ≤60 s
  staleness; when D1 is unreachable (or its breaker is OPEN) the last known
  value is used, so a long outage can under-count spend beyond the 60 s bound.
  Acceptable: D1 outage already degrades sessions to best-effort; the cap is a
  budget guard, not a billing system. Unit test: read-failure → last known.
- **query_events analytics writing lands with task 11 (CP5)**: at CP3 the spend
  cap READS `SUM(query_events.cost)` (locked tests seed rows in local SQLite);
  the pipeline does not yet write analytics rows, so deployed MTD spend stays
  0 until task 11 wires the writer. Recorded as sequencing, not a CP3 gap.

## Task 9 — Load limits + availability (deferred deployed measurement)

- **Local rate logic locks at CP3** (R6.S1): token bucket (2 rps, burst 20) +
  in-flight semaphore(20) → 429 + Retry-After; unit tests with a deterministic
  clock + the locked burst test.
- **DEFERRED — deployed-service NFR measurement**: the k6 ramp
  (`scripts/load.js`) against the deployed warm URL, cold-start ≤60 s via CF
  dashboard/wrangler tail sleep→ready timestamps, and retrieval/ttft/total p95
  (R6.S2, R5.S5) lock at **Checkpoint 13-14 (tasks 13-14)**. No deploy exists at
  CP3, so no deployed measurement was attempted; k6 is not installed in the CP3
  environment. The keep-warm/pre-warm cron wiring is in `deploy/wrangler.jsonc`
  (Mon–Fri 07:55 pre-warm + every 5 min 08:00–20:00 UTC); the scheduled handler
  that pings `/health` lands with task 13.
- **Cold start**: slim image + index load at boot (best-effort preload; lazy
  load on first search if the index is absent). The ≤60 s number is a design
  budget until the CF-observed measurement at Checkpoint 13-14.
