## ADDED Requirements

### Requirement: [R10] Reproducible deploy and cost cap
The service SHALL deploy to Cloudflare from the repository with an idempotent command, expose a public URL with reviewer access and logs, and stay within the monthly cost cap.

#### Scenario: [R10.S1] Idempotent deploy (source: D013)
- **WHEN** `wrangler deploy` runs twice from a clean checkout
- **THEN** both runs succeed with no manual UI steps and the service is reachable at a public URL.

#### Scenario: [R10.S2] Reviewer access and observability (source: D009)
- **WHEN** reviewers open the public URL
- **THEN** they log in with the emailed password, and logs/container status are visible via `wrangler tail` or the hosting dashboard.

#### Scenario: [R10.S3] Cost cap (source: D008)
- **WHEN** monthly cost is computed at 1,000 queries/day
- **THEN** the total (Workers Paid + container + Workers AI + D1) is ≤ $75.

### Requirement: [R11] Documentation and proposal
The repo SHALL contain the assignment deliverables in our own words: a ≤3-page proposal, service docs, a runbook, a cut matrix and the agent prompts.

#### Scenario: [R11.S1] Proposal covers required sections (source: user)
- **WHEN** proposal.md is read
- **THEN** it covers audience/problem, verifiable FR+NFR, how we know it worked, rollout/handoff, risks/assumptions/open questions, in ≤3 pages (proxy: ≤1500 words or a rendered PDF ≤3 pages).

#### Scenario: [R11.S2] Runbook reproduces deploy (source: user)
- **WHEN** a reviewer follows docs/runbook.md
- **THEN** they rebuild the corpus, run the eval, and redeploy with no manual UI steps.

#### Scenario: [R11.S3] Cut matrix and prompts present (source: user)
- **WHEN** the repo is inspected
- **THEN** docs/known-limits.md lists conscious cuts with production-gap notes, and docs/agent-prompts.md holds the prompts given to AI agents.