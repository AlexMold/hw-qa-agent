-- Initial D1 schema for TaxDome Help Q&A (schema only, no data logic).

CREATE TABLE sessions (
  id TEXT PRIMARY KEY,
  agent_id TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  last_active_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  turn_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE turns (
  id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(id),
  seq INTEGER NOT NULL,
  question_sanitized TEXT NOT NULL,
  answer TEXT NOT NULL,
  trace_id TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  UNIQUE (session_id, seq)
);

CREATE TABLE traces (
  trace_id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL REFERENCES sessions(id),
  agent_id TEXT NOT NULL,
  outcome TEXT NOT NULL,
  total_ms INTEGER NOT NULL,
  cost INTEGER NOT NULL DEFAULT 0, -- micro-USD (USD x 1e6); $75 cap = 75000000 units
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE spans (
  id TEXT PRIMARY KEY,
  trace_id TEXT NOT NULL REFERENCES traces(trace_id),
  name TEXT NOT NULL,
  start_ms INTEGER NOT NULL,
  duration_ms INTEGER NOT NULL,
  attrs_json TEXT,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE feedback (
  id TEXT PRIMARY KEY,
  trace_id TEXT NOT NULL REFERENCES traces(trace_id),
  session_id TEXT NOT NULL REFERENCES sessions(id),
  comment_sanitized TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE TABLE query_events (
  id TEXT PRIMARY KEY,
  question_hash TEXT NOT NULL,
  topics TEXT,
  abstained INTEGER NOT NULL DEFAULT 0,
  top_score REAL,
  cited_urls TEXT,
  cost INTEGER NOT NULL DEFAULT 0, -- micro-USD (USD x 1e6); $75 cap = 75000000 units
  latency_ms INTEGER NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- Retention lookups on created_at.
CREATE INDEX idx_sessions_created_at ON sessions(created_at);
CREATE INDEX idx_turns_created_at ON turns(created_at);
CREATE INDEX idx_traces_created_at ON traces(created_at);
CREATE INDEX idx_spans_created_at ON spans(created_at);
CREATE INDEX idx_feedback_created_at ON feedback(created_at);
CREATE INDEX idx_query_events_created_at ON query_events(created_at);

-- Session and trace lookups.
CREATE INDEX idx_turns_session_id ON turns(session_id);
CREATE INDEX idx_traces_session_id ON traces(session_id);
CREATE INDEX idx_spans_trace_id ON spans(trace_id);
CREATE INDEX idx_feedback_session_id ON feedback(session_id);
CREATE INDEX idx_feedback_trace_id ON feedback(trace_id);
CREATE INDEX idx_query_events_question_hash ON query_events(question_hash);
