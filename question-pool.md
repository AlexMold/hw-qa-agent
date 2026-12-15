# Requirements — TaxDome Help Q&A

13 requirements. Q1-Q6 and Q13 blockers, Q7-Q10 design-shaping, Q11-Q12 roadmap.
The full internal text with rationale, verification method and measured-vs-unverified notes lives in `assumptions.md`.

| # | Group | Question | Our default | If the answer differs |
|---|---|---|---|---|
| Q1 | NFR load | How many Support agents will use it, and how many questions per day? | ≤1,000 queries/day expected; rate limits ≤20 in-flight requests and ≤2 rps for spikes ≤60 s | 10× volume changes hosting, caching, rate limits and the cost cap |
| Q2 | FR quality | What wrong-answer rate is acceptable, and what must never be wrong? | ≥85% acceptable answers and ≥90% citation precision on 50 in-corpus questions; ≥9/10 correct abstention on 10 out-of-corpus questions; payments, permissions and tax topics always cite and add a "not certain - verify in the article" line | Near-zero tolerance forces human-in-the-loop before send |
| Q3 | NFR security | Please confirm the service has no access to client records or internal systems - it reads only public help-center content. The only client data it sees is what a user types into the question box, which we redact in logs. Correct? | No TaxDome app or database access; user-typed names redacted in logs, 30-day retention, no training on queries | Any access to client records changes the security model and the reviewer list |
| Q4 | delivery | We will use deepseek-v3 (~$0.0016/query, ~$48/month at 1,000 queries/day). Is that acceptable? | deepseek-v3, ≤$75/month | A required vendor or a lower cap changes the model class and the latency budget |
| Q5 | FR scope | Is it OK to limit v1 to the Support team? CS, Sales and Onboarding go to the roadmap. | Support only; how-to and troubleshooting from the help center | A wider v1 audience multiplies the FR set, the eval set and the load |
| Q6 | NFR freshness | Who owns help-center updates, and how often does content change? | Daily re-ingest 03:00 UTC, staleness ≤24 h, full rebuild ≤15 min | Frequent edits need incremental ingestion or a webhook |
| Q7 | NFR latency | Is a streamed answer acceptable, and what wait is tolerable? | First token ≤2 s, complete answer p95 ≤10 s at 1,000 queries/day, retrieval p95 ≤300 ms | A tighter budget forces cached answers or a smaller model |
| Q8 | FR output | Short steps plus a link, or a drafted reply to paste to a client? | Short grounded answer + steps + source links; not client-facing prose | Client-facing drafts raise the quality bar and invalidate the reference answers |
| Q9 | FR feedback | Do you want a "wrong answer" control, and who triages it? | Thumbs down + free text, logged, reviewed weekly by the service owner | No triage owner makes the feedback loop dead weight |
| Q10 | NFR availability | Business hours or 24/7? | Business hours Mon-Fri 08:00-20:00 UTC, cold start ≤60 s | 24/7 rules out free-tier cold starts |
| Q11 | FR languages | v1 answers in English from the English corpus. Do you later want the de/es/fr/it/ja/ro help centers too? | English only in v1; other locales are roadmap | Six more locales multiply corpus size and eval work |
| Q12 | FR analytics | Do you want question-frequency and cited-article analytics to reveal help-center content gaps? | Log the data, no dashboard in v1 | A content-gap feedback loop becomes a second deliverable |
| Q13 | NFR data access | help.taxdome.com sits behind a Cloudflare bot check, so plain HTTP fetches return 403. The brief requires the corpus to be rebuildable from our ingestion script alone. Is there an accessible source - a sitemap, an export or an API - or a way to allow our crawler? | We crawl through a real browser session and commit the corpus plus the script; 691 pages (2.5M chars) are already captured | An export or API makes ingestion reproducible; without one we ship browser-driven ingestion or a committed snapshot and document the gap |
