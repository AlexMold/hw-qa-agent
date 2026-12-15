## ADDED Requirements

### Requirement: [R1] Two-mode ingestion
The ingestion script SHALL rebuild the corpus in two modes — live (Playwright browser session) and snapshot (committed corpus) — so a reviewer can rebuild from the repository alone.

#### Scenario: [R1.S1] Snapshot rebuild offline (source: D011)
- **WHEN** `python -m ingest --source=snapshot` runs on a clean checkout with no API key
- **THEN** it chunks the corpus on h1–h3 boundaries (~1800 chars, ~350 overlap) with Title/Category/URL/locale=en/audience=support metadata and sha256 per chunk, rebuilds fts5.db + vectors.npy + manifest.json from the committed corpus + embeddings cache, exits 0, and the measured chunk count matches the committed manifest (resolves A-05).

#### Scenario: [R1.S2] Live crawl (source: D011)
- **WHEN** `python -m ingest --source=live` runs with Playwright in Docker
- **THEN** it fetches help.taxdome.com pages through a real browser session, writes markdown + frontmatter per page, and reports ok/fail/challenged counts.

#### Scenario: [R1.S3] Live challenge fallback (source: user)
- **IF** the live crawl hits a Cloudflare challenge (challenged > 0 or ok below the previous manifest's page count)
- **THEN** ingest exits non-zero with a diagnostic, does NOT overwrite the committed snapshot, and CI falls back to snapshot mode with an alert.

### Requirement: [R2] Index anomaly guard and nightly refresh
The index SHALL refuse a degraded rebuild and refresh nightly by CI redeploy.

#### Scenario: [R2.S1] Anomaly guard refuses bad swap (source: D011)
- **IF** a rebuild parses fewer non-empty articles than 90% of the previous manifest
- **THEN** the blue/green swap is refused and the previous index stays active.

#### Scenario: [R2.S2] Nightly CI refresh (source: D013)
- **WHEN** the CI cron runs at 03:00 UTC
- **THEN** it rebuilds the index and redeploys via `wrangler deploy` within 15 min, keeping staleness ≤24 h.