## ADDED Requirements

### Requirement: [R1] Bootable stub application
The project SHALL provide a FastAPI stub app that boots in Docker and serves /health, /openapi.json and the enumerated product routes as 501, without product behavior.

#### Scenario: [R1.S1] Stub boots (source: user)
- **WHEN** the image is built and the container starts (`docker run -d -p 8000:8000 qa-scaffold`)
- **THEN** GET /health returns 200 `{"status":"ok"}` and GET /openapi.json returns a valid OpenAPI 3.1 document within 60 s of boot (image build time excluded).

#### Scenario: [R1.S2] Product routes enumerated and unimplemented (source: user)
- **WHEN** a client calls POST /api/auth/login, POST /api/chat, GET /api/sessions/{id} or POST /api/feedback
- **THEN** each returns 501 Not Implemented (not 404), and the OpenAPI snapshot declares all four routes with their request/response models.

### Requirement: [R2] Static gate suite
The project SHALL enforce eleven lint/type/test/coupling/secret gates that exit non-zero on violation, and the suite SHALL complete within 60 s.

#### Scenario: [R2.S1] Gates pass on clean skeleton (source: user)
- **WHEN** `scripts/gates.sh` runs on the scaffold
- **THEN** ruff, mypy, pytest, import-linter, eslint, tsc, vitest, dependency-cruiser, openapi-drift, gitleaks and hadolint all exit 0, and the suite completes in <60 s (timed).

#### Scenario: [R2.S2] Gate fails on violation (source: user)
- **IF** a lint error, a type error, a coupling violation or a committed secret is introduced
- **THEN** the corresponding gate exits 1 (negative smoke check) and CI fails.

### Requirement: [R3] OpenAPI contract and frontend codegen
The OpenAPI document SHALL be the single interface truth; frontend types are generated from it and a CI drift gate fails on a stale snapshot or stale generated types.

#### Scenario: [R3.S1] Codegen produces types (source: D018)
- **WHEN** `npm run codegen` runs against contracts/openapi.json
- **THEN** web/src/api/generated/schema.ts is produced and `tsc --noEmit` exits 0.

#### Scenario: [R3.S2] Drift gate fails on stale snapshot or types (source: D018)
- **IF** a backend route model changes without regenerating contracts/openapi.json and web/src/api/generated/schema.ts
- **THEN** scripts/check-openapi-drift.sh exits 1 (compares both the snapshot and the codegen output).

### Requirement: [R4] Module coupling contracts
Import boundaries SHALL be enforced by import-linter (backend layers) and dependency-cruiser (web isolation).

#### Scenario: [R4.S1] Backend layer contract holds (source: D018)
- **WHEN** `lint-imports` runs on the backend
- **THEN** the layered contract (api → rag → retrieval/llm/store ports) passes with exit 0 against the real stub modules.

#### Scenario: [R4.S2] Web cannot import backend (source: D018)
- **IF** web source imports a backend module
- **THEN** dependency-cruiser exits 1.