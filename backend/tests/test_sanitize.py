"""Task 4 differential test: labelled PII strings vs sanitizer output (A7).

Ground truth = human-labelled pairs (raw form -> expected token, raw must vanish).
"""

import logging

from taxdome_qa.rag.sanitize import PIIFilter, sanitize

# (labelled input, expected token, raw substring that must not survive)
CASES = [
    ("write to john.smith@example.com please", "[EMAIL]", "john.smith@example.com"),
    ("call +1 555 123 4567 now", "[PHONE]", "+1 555 123 4567"),
    ("card 4111 1111 1111 1111 expired", "[CARD_NUMBER]", "4111 1111 1111 1111"),
    ("card 4111111111111111 expired", "[CARD_NUMBER]", "4111111111111111"),
    ("account 123456789 is locked", "[ACCOUNT_ID]", "123456789"),
    ("Account ID: 987654321", "[ACCOUNT_ID]", "987654321"),
    ("tax id 12-3456789 missing", "[TAX_ID]", "12-3456789"),
    ("Client John Smith asks", "[CLIENT_NAME]", "John Smith"),
    ("Mr. Smith called", "[CLIENT_NAME]", "Smith"),
]


def test_labelled_pii_redacted() -> None:
    for text, token, raw in CASES:
        out = sanitize(text)
        assert token in out, (text, out)
        assert raw not in out, (text, out)


def test_clean_question_unchanged() -> None:
    q = "how do I reset a password for a client account?"
    assert sanitize(q) == q


def test_full_pii_question() -> None:
    q = (
        "Client John Smith (john.smith@example.com, +1 555 123 4567, "
        "account 123456789, card 4111 1111 1111 1111) asks how to reset a password."
    )
    out = sanitize(q)
    for raw in ("John Smith", "john.smith@example.com", "+1 555 123 4567", "123456789",
                "4111 1111 1111 1111"):
        assert raw not in out
    assert "[CLIENT_NAME]" in out and "[ACCOUNT_ID]" in out
    assert "how to reset a password" in out  # non-PII text survives


def test_pii_log_filter() -> None:
    record = logging.LogRecord(
        "t", logging.INFO, __file__, 1, "leak john.smith@example.com", None, None
    )
    assert PIIFilter().filter(record) is True
    assert "john.smith@example.com" not in record.getMessage()
    assert "[EMAIL]" in record.getMessage()
