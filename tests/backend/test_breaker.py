"""R12.S1 per-upstream circuit breakers (D019/D020).

Scenario: [R12.S1]
Counted failures = 5xx/timeout/connection; 429 capacity is excluded (it triggers
the R5.S6 fallback retry). Cooldown is overridden to 1 s via the coined
BREAKER_COOLDOWN_SECONDS test seam so half-open recovery fits the suite bound.
"""

from __future__ import annotations

import time

from harness import ask, event_names


def _chat(client, token, question="how do I reset a password?"):
    res = client.post(
        "/api/chat", json={"question": question}, headers={"Authorization": f"Bearer {token}"}
    )
    from harness import parse_sse

    return res, parse_sse(res.text) if res.status_code == 200 else []


def test_r12_s1_opens_after_consecutive_failures_and_fails_fast(
    client, token, index_ready, mock_ai, capfd
) -> None:
    """[R12.S1] 5 consecutive counted failures -> OPEN -> fail fast (no upstream call)."""
    capfd.readouterr()
    mock_ai.chat_script = ["fail500"] * 12
    for _ in range(4):  # each request burns primary + fallback = 2 counted failures
        res, events = _chat(client, token)
        assert res.status_code == 200
        assert "error" in event_names(events)
    calls_before = len(mock_ai.chat_calls)
    assert calls_before >= 5
    mock_ai.chat_script = ["ok"]
    res, events = _chat(client, token)
    assert "error" in event_names(events), "OPEN breaker must fail fast"
    assert len(mock_ai.chat_calls) == calls_before, "OPEN breaker must not call the upstream"
    logs = capfd.readouterr().out.lower()
    assert "breaker" in logs or "circuit" in logs, "state transitions must be logged"


def test_r12_s1_429_excluded_from_breaker(client, token, index_ready, mock_ai) -> None:
    """[R12.S1] 429 capacity errors do not count toward the breaker."""
    mock_ai.chat_script = ["fail429"] * 24
    for _ in range(10):  # >= 10 requests, all 429 -> breaker must stay CLOSED
        _chat(client, token)
    mock_ai.chat_script = ["ok"]
    res, events = _chat(client, token)
    assert "done" in event_names(events), "breaker must stay CLOSED on 429-only failures"


def test_r12_s1_half_open_probe_recovers(client, token, index_ready, mock_ai) -> None:
    """[R12.S1] after the cooldown a lazy half-open probe runs on the next request
    and closes the breaker on success."""
    mock_ai.chat_script = ["fail500"] * 12
    for _ in range(4):
        _chat(client, token)
    time.sleep(1.2)  # BREAKER_COOLDOWN_SECONDS=1 (test seam)
    mock_ai.chat_script = ["ok"]
    calls_before = len(mock_ai.chat_calls)
    res, events = _chat(client, token)
    assert len(mock_ai.chat_calls) > calls_before, "half-open probe must reach the upstream"
    assert "done" in event_names(events), "successful probe must close the breaker"
    res, events = _chat(client, token)
    assert "done" in event_names(events), "breaker must stay CLOSED after recovery"


def test_r12_s1_embeddings_open_yields_sse_error(client, token, index_ready, mock_ai) -> None:
    """[R12.S1] embeddings breaker OPEN -> SSE error (the cosine gate cannot run)."""
    mock_ai.embed_mode = "fail500"
    for _ in range(6):
        res, events = _chat(client, token)
        assert "error" in event_names(events), f"embed failure must surface as SSE error: {events}"
    calls_before = len(mock_ai.embed_calls)
    res, events = _chat(client, token)
    assert "error" in event_names(events)
    assert len(mock_ai.embed_calls) == calls_before, "OPEN embeddings breaker must fail fast"


def test_r12_s1_d1_breaker_best_effort(client, token, index_ready, db) -> None:
    """[R12.S1] D1 breaker -> best-effort: answers are still delivered."""
    import os

    os.chmod(db, 0o444)  # real store failure: writes abort, reads work
    try:
        for _ in range(6):
            res, events = _chat(client, token)
            assert res.status_code == 200
            assert "done" in event_names(events), (
                f"D1 failure must be best-effort, answer still delivered: {events}"
            )
    finally:
        os.chmod(db, 0o644)
