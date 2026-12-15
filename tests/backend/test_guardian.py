"""R5.S3 sensitive-topic guard + invariant I4 (cite-or-abstain on sensitive topics).

Scenarios: [R5.S3]
Invariant I4: a payments/permissions/tax Answer always carries >=1 valid Citation
plus the Advisory line, or it is an Abstention.
"""

from __future__ import annotations

import json

from harness import ask, chunk0_url, event_names

ADVISORY = "not certain - verify in the article"


def test_r5_s3_sensitive_answer_carries_citation_and_advisory(
    client, token, index_ready, mock_ai
) -> None:
    """[R5.S3] payments question with a valid citation -> Answer + Advisory."""
    url = chunk0_url()
    mock_ai.chat_script = [
        {"type": "ok", "answer": f"1. Open Settings.\n2. Update the card.\nSource: {url}"}
    ]
    _, events = ask(client, token, "how do I update my payment settings?")
    done = [d for e, d in events if e == "done"]
    assert done, f"sensitive answer with valid citation must be delivered: {events}"
    payload = json.dumps(done[0])
    assert ADVISORY in payload, f"missing advisory line: {payload[:300]}"
    assert len(done[0].get("citations", [])) >= 1


def test_r5_s3_sensitive_without_valid_citation_abstains(client, token, index_ready, mock_ai) -> None:
    """[R5.S3] / invariant I4: sensitive question, no valid citation -> Abstention."""
    mock_ai.chat_script = [
        {
            "type": "ok",
            "answer": "1. Change it.\nSource: https://help.taxdome.com/en/articles/fake-xyz",
        }
    ]
    _, events = ask(client, token, "how do I change tax settings for my account?")
    names = event_names(events)
    assert "abstention" in names, f"sensitive answer without valid citation must abstain: {names}"
    completed = [
        d for e, d in events if e == "done" and d.get("answer") and not d.get("abstained")
    ]
    assert not completed, "no completed sensitive Answer without a valid citation"
