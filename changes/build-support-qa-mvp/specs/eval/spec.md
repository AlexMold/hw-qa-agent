## ADDED Requirements

### Requirement: [R9] Gold-set evaluation
The repo SHALL contain a self-owned 60-question gold set and a one-command runner that measures the Q2 quality bar and the latency/cost budgets with a fixed named judge.

#### Scenario: [R9.S1] Gold set composition (source: D006)
- **WHEN** the eval corpus is inspected
- **THEN** it holds 60 GoldQuestions (50 in-corpus + 10 out-of-corpus), each with a reference answer, expected citations, topic and in_corpus flag; a separate labelled calibration split (not part of the 60) tunes the abstention threshold.

#### Scenario: [R9.S2] Runner metrics and gate (source: user)
- **WHEN** `python -m eval.run` executes against the deployed or local service
- **THEN** a fixed named judge (`@cf/zai-org/glm-5.3` with a pinned rubric prompt) scores acceptability; the runner reports acceptable-answer rate, citation precision (denominator = 50 in-corpus questions), abstention correctness (10 out-of-corpus), advisory coverage, retrieval/ttft/total p95 and cost; it exits 0 iff acceptable ≥85%, citation precision ≥90%, abstention ≥9/10 and advisory coverage = 100% on sensitive topics. The human spot check on 10 questions is reported but outside the exit code.

#### Scenario: [R9.S3] Model fallback rerun (source: D015)
- **IF** acceptable < 85% after prompt/guard tuning
- **THEN** the runner supports switching CHAT_MODEL to `@cf/openai/gpt-oss-120b` via env (local: restart; deployed: redeploy) and re-running (named reopen condition).