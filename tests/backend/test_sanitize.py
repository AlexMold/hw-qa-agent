"""R5.S4 PII redaction before egress + invariant I2 (no raw question/PII in logs).

Scenarios: [R5.S4]
Invariant I2: no raw question text or CLIENT PII in stdout/logs; only the
SanitizedQuestion is stored in D1 turns (pseudonymous agentId exempt).
Observed at the real boundaries: mock Workers AI egress, real SQLite turn row,
process stdout/stderr (capfd).
"""

from __future__ import annotations

import json

from harness import ask, db_connect

PII_QUESTION = (
    "Client John Smith (john.smith@example.com, +1 555 123 4567, "
    "account 123456789, card 4111 1111 1111 1111) asks how to reset a password."
)
RAW_PII = [
    "John Smith",
    "john.smith@example.com",
    "+1 555 123 4567",
    "123456789",
    "4111 1111 1111 1111",
]


def test_r5_s4_pii_redacted_before_llm_and_storage(
    client, token, index_ready, mock_ai, db, capfd
) -> None:
    """[R5.S4] PII replaced with tokens BEFORE any LLM call and before logging."""
    capfd.readouterr()  # drain boot noise
    _, events = ask(client, token, PII_QUESTION)
    assert [e for e, _ in events if e == "done"], f"no done event: {events}"

    # egress boundary: neither chat nor embeddings may carry raw PII
    egress = json.dumps([c["body"] for c in mock_ai.chat_calls]) + json.dumps(
        [c["body"] for c in mock_ai.embed_calls]
    )
    for raw in RAW_PII:
        assert raw not in egress, f"raw PII {raw!r} reached the LLM boundary"
    assert "[CLIENT_NAME]" in egress, "name must be tokenized"
    assert "[ACCOUNT_ID]" in egress, "account id must be tokenized"

    # storage boundary: only the SanitizedQuestion is stored
    con = db_connect(db)
    rows = con.execute("SELECT question_sanitized FROM turns").fetchall()
    con.close()
    assert rows, "turn must be stored"
    stored = " ".join(r["question_sanitized"] for r in rows)
    for raw in RAW_PII:
        assert raw not in stored, f"raw PII {raw!r} stored in turns"
    assert "[CLIENT_NAME]" in stored and "[ACCOUNT_ID]" in stored


def test_i2_no_raw_question_in_stdout(client, token, index_ready, capfd) -> None:
    """Invariant I2: stdout never contains raw question text or client PII."""
    capfd.readouterr()
    ask(client, token, PII_QUESTION)
    captured = capfd.readouterr()
    logs = captured.out + captured.err
    for raw in RAW_PII:
        assert raw not in logs, f"raw PII {raw!r} leaked to stdout/stderr"
    assert PII_QUESTION not in logs, "raw question text leaked to logs"
