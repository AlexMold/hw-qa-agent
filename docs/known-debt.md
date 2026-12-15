# Known debt

Open issues deferred past the MVP deadline. Each entry says what, why, and what triggers revisiting it.

| check | task | finding | verdict |
|---|---|---|---|
| C7 | scaffold-cp1 | ports.py utcnow() returns local-tz aware time (datetime.now().astimezone()), not UTC; mixes formats with D1 created_at Z strings. Fix: datetime.now(timezone.utc). Trigger: MVP task 5/11 (stores). | DEGRADE |
| C12 | scaffold-cp1 | FeedbackRequest.rating (1-5) in the OpenAPI contract has no schema column; proposal Data design omits rating. Reconcile: remove rating or add column in 0002+. Trigger: MVP task 11 (feedback). | DEGRADE |
| S1 | scaffold-cp1 | gitleaks.toml allowlists reviews/gates-checkpoint-1.log; a secret pasted there passes the gate. Remove allowlist, redact log content at write time. Trigger: MVP security/deploy task. | DEGRADE |
| S5 | scaffold-cp1 | No CVE audit gate (pip-audit/npm audit); base image python:3.12-slim is a mutable tag; CI actions pinned to major tags v4/v5. Add audits + digest pin. Trigger: MVP task 13 (deploy). | DEGRADE |
| C6 | scaffold-ship | anti-slop new finding: function_clone_cluster in backend/src/taxdome_qa/ports.py (deficit 29.744) — stub Protocol method bodies share `...` placeholders. Report-only DEGRADE; resolves when the MVP implements real adapter bodies. Trigger: MVP tasks 5/6/11 (adapters). | DEGRADE |
| C6 | mvp-cp1 | anti-slop god_function chunk_page (ingest/chunk.py:86) + crawl_pages (ingest/crawl.py:88): both under 200 lines (~48/~68) but high cyclomatic complexity (nested emit closure + greedy packing; async worker within gather+semaphore). Gate passes, tests hold — complexity signal, not BLOCK. Trigger: refactor if ingest grows (task 13 deploy / future). | DEGRADE |
| C9 | mvp-cp1 | ingest failure paths (swap refusal, run_live challenge) emit plain-text stderr diagnostics, no structured/machine-readable format or per-failure metric. Auth failures already emit structured JSON (adequate). Trigger: MVP task 11 (observability, CP5) adds traces/spans + structured failure logging. | DEGRADE |
| contract | mvp-cp2 | SSE error payload key: proposal Data Design (line 50) specifies error {code}, pipeline.py emits {message} (L201/211/250/258); locked test_pipeline.py asserts event NAME only, not payload key. Error event functions, locked tests pass. Reconcile key to {code} per approved proposal at task 11 (contract re-dump) BEFORE task 12 (web UI consumes error event), or amend proposal Data Design. Coordinator-observed (void1 F3); round-2 PASS review did not flag. | DEGRADE |
