# platform — living spec

## Requirements

### Requirement: Reproducible deploy and cost cap
The service SHALL deploy to Cloudflare from the repository with an idempotent command, expose a public URL with reviewer access and logs, and stay within the monthly cost cap.

#### Scenario: Idempotent deploy
- **WHEN** `wrangler deploy` runs twice from a clean checkout
- **THEN** both runs succeed with no manual UI steps and the service is reachable at a public URL.

#### Scenario: Reviewer access and observability
- **WHEN** reviewers open the public URL
- **THEN** they log in with the emailed password, and logs/container status are visible via `wrangler tail` or the hosting dashboard.

#### Scenario: Cost cap
- **WHEN** monthly cost is computed at 1,000 queries/day
- **THEN** the total (Workers Paid + container + Workers AI + D1) is ≤ $75.

### Requirement: Documentation and proposal
The repo SHALL contain the assignment deliverables in our own words: a ≤3-page proposal, service docs, a runbook, a cut matrix and the agent prompts.

#### Scenario: Proposal covers required sections
- **WHEN** proposal.md is read
- **THEN** it covers audience/problem, verifiable FR+NFR, how we know it worked, rollout/handoff, risks/assumptions/open questions, in ≤3 pages (proxy: ≤1500 words or a rendered PDF ≤3 pages).

#### Scenario: Runbook reproduces deploy
- **WHEN** a reviewer follows docs/runbook.md
- **THEN** they rebuild the corpus, run the eval, and redeploy with no manual UI steps.

#### Scenario: Cut matrix and prompts present
- **WHEN** the repo is inspected
- **THEN** docs/known-limits.md lists conscious cuts with production-gap notes, and docs/agent-prompts.md holds the prompts given to AI agents.
