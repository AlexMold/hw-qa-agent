# Answers from TaxDome — 2026-12-10

Diego Vázquez (TA) consulted the team and replied in writing. This file
summarises what was confirmed and what was left to us. It is a tracked
artefact, written in our own words.

## What was confirmed

- The service reads **only publicly available help-center content**. No
  client records, no internal systems, no database access (Q3). We must
  explain how we handle client data typed into a question: what we redact,
  what we log, and how long we keep it.
- **English only** for v1 (Q11). No other locales.
- **Streaming is fine** (Q7).
- The help-center content **changes daily** (Q6). We must explain how we
  built the corpus.
- **No sitemap, no export, no API** for the help center (Q13). The corpus
  must still be **rebuildable from the ingestion script alone** (the brief's
  ground rule, confirmed again).

## What was left to us

Everything else: load targets, quality bar, model and cost cap, audit
audience (Support / CS / Sales / Onboarding), latency budgets, output
format, feedback mechanism, availability window, and analytics depth. Simple
logs are enough if we track analytics.

Our defaults from December 8 (Q1-Q13 with proposed numeric targets in
`question-pool.md` and the assumption register in `assumptions.md`) are
valid for all of these.

## What changed from our defaults

- **Q13 (data access)**: our default asked for a sitemap/export/API as the
  preferred option with browser crawl as the fallback. The fallback is now
  the only option. The two-mode ingest strategy (Playwright `--source=live`
  + committed snapshot `--source=snapshot`) becomes design-critical, not a
  nice-to-have.
- **Deadline**: moved from December 14 to **December 16, afternoon
  (UTC+0)**.

## Design implications

1. The two-mode ingestion script is mandatory, not optional.
2. The PII handling, logging and retention explanation is a graded section
   of the proposal — it must be concrete, not a handwave.
3. The corpus-build explanation (how we crawl, chunk, index, and make it
   reproducible) is explicitly requested.
4. Our assumptions A-01 through A-11 stand as written, with A-11
   (browser-session crawl + committed corpus) upgraded from "unverified
   headless" to "confirmed: no other source exists."