## ADDED Requirements

### Requirement: [R8] Chat web UI
The frontend SHALL provide a multi-turn chat over the OpenAPI contract using assistant-ui, with login, source links, feedback and session control.

#### Scenario: [R8.S1] Chat flow renders (source: user)
- **WHEN** an agent logs in and asks a question
- **THEN** assistant-ui renders the streamed answer with clickable source links to help.taxdome.com and a thumbs-down control; the API client uses openapi-fetch with generated types (`tsc --noEmit` fails on contract mismatch).

#### Scenario: [R8.S2] Multi-turn and new session (source: D016)
- **WHEN** the agent sends a follow-up
- **THEN** the thread shows prior turns and the new answer; a "new session" control resets the thread and creates a fresh session.

#### Scenario: [R8.S3] Login and 401 handling (source: D014)
- **WHEN** the password form submits
- **THEN** the JWT is stored and sent as Bearer; on a 401 the UI returns to the login form.