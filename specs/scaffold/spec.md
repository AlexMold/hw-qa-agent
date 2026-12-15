# scaffold — living spec

## Requirements

### Requirement: Bootable stub application
The project SHALL provide a FastAPI stub app that boots in Docker and serves /health, /openapi.json and the enumerated product routes as 501, without product behavior.

#### Scenario: Stub boots
- **WHEN** the image is built and the container starts (`docker run -d -p 8000:8000 qa-scaffold`)
- **THEN** GET /health returns 200 `{"status":"ok"}` and GET /openapi.json returns a valid OpenAPI 3.1 document within 60 s of boot (image build time excluded).

#### Scenario: Product routes enumerated and unimplemented
- **WHEN** a client calls POST /api/auth/login, POST /api/chat, GET /api/sessions/{id} or POST /api/feedback
- **THEN** each returns 501 Not Implemented (not 404), and the OpenAPI snapshot declares all four routes with their request/response models.

### Requirement: Static gate suite
The project SHALL enforce eleven lint/type/test/coupling/secret gates that exit non-zero on violation, and the suite SHALL complete within 60 s.

#### Scenario: Gates pass on clean skeleton
- **WHEN** `scripts/gates.sh` runs on the scaffold
- **THEN** ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks and hadolint all exit 0, and the suite completes in <60 s (timed).

#### Scenario: Gate fails on violation
- **IF** a lint error, a type error, a coupling violation or a committed secret is introduced
- **THEN** the corresponding gate exits 1 (negative smoke check) and CI fails.

### Requirement: OpenAPI contract and frontend codegen
The OpenAPI document SHALL be the single interface truth; frontend types are generated from it and a CI drift gate fails on a stale snapshot or stale generated types.

#### Scenario: Codegen produces types
- **WHEN** `npm run codegen` runs against contracts/openapi.json
- **THEN** web/src/api/generated/schema.ts is produced and `tsc --noEmit` exits 0.

#### Scenario: Drift gate fails on stale snapshot or types
- **IF** a backend route model changes without regenerating contracts/openapi.json and web/src/api/generated/schema.ts
- **THEN** scripts/check-openapi-drift.sh exits 1 (compares both the snapshot and the codegen output).

### Requirement: Module coupling contracts
Import boundaries SHALL be enforced by import-linter (backend layers) and dependency-cruiser (web isolation).

#### Scenario: Backend layer contract holds
- **WHEN** `lint-imports` runs on the backend
- **THEN** the layered contract (api → rag → retrieval/llm/store ports) passes with exit 0 against the real stub modules.

#### Scenario: Web cannot import backend
- **IF** web source imports a backend module
- **THEN** dependency-cruiser exits 1.
