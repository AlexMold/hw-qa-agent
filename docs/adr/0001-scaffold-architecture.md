# 0001. Scaffold architecture: monorepo ports/adapters, gate suite, OpenAPI contract

Date: 2026-12-15

## Context
Greenfield TaxDome Help Q&A take-home (6–7 h budget). The user requires minimal coupling between modules, an iterative coordinator (structure → module skeletons → contracts/tests → implementation), and a FE/BE contract described with OpenAPI and code-generated on the frontend. The backend is Python FastAPI and the UI is TypeScript (brief preference, D012). The repo is the graded submission; every NFR claim needs a runnable check (D003).

## Decision
Monorepo: `backend/` (FastAPI, layered modules api → rag → retrieval/llm/store with ports/adapters), `web/` (React 19 + Vite + TS + assistant-ui), `ingest/` and `eval/` (Python CLI, created in the MVP change), `contracts/openapi.json` (committed snapshot), `deploy/` (Dockerfile, wrangler.jsonc, D1 migrations), CI. Eleven gates: ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks, hadolint — each with a negative smoke (inject → exit 1 → revert) and a <60 s suite budget. OpenAPI truth = FastAPI auto-generated, committed snapshot, `openapi-typescript` codegen to `web/src/api/generated/schema.ts`, CI drift gate comparing both the snapshot and the generated types. Coupling enforced by import-linter (backend layers) and dependency-cruiser (web must not import backend).
Rejected: Nx/Turborepo (overkill for one service); hand-written openapi.yaml as source of truth (duplicates FastAPI Pydantic truth); a separate auth microservice (D014: middleware + minter inside the API).

## Consequences
Easier: minimal coupling is enforced by gates, not convention; one interface truth with frontend codegen; every NFR has a runnable check; the stub app boots so the MVP `/tests` RED fails on assertion, not on boot.
Harder: eleven gates to maintain; the drift gate requires committing generated types; stub Protocol bodies in `ports.py` trigger an anti-slop `function_clone_cluster` finding (DEGRADE, resolves when the MVP implements real adapter bodies — known-debt C6).
Reopen condition: a second service, a non-FastAPI backend, or a contract surface that FastAPI cannot generate appears → amend D021 with a superseding row.