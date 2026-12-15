"""Task 8 unit: breaker state machine + guarded adapters (R12.S1, D020).

Deterministic thresholds with an injected cooldown (no env dependence).
Counted failures = 5xx/timeout/connection; 429/other 4xx excluded.
"""

from __future__ import annotations

import time
from collections.abc import Iterator, Sequence

import pytest

from taxdome_qa.llm.workers_ai import WorkersAIError
from taxdome_qa.rag.breaker import (
    BreakerOpen,
    CircuitBreaker,
    GuardedChat,
    GuardedEmbedder,
    counted_failure,
)


def _fail_five(b: CircuitBreaker) -> None:
    for _ in range(5):
        b.before_call()
        b.record_failure()


def test_opens_after_5_consecutive_success_resets() -> None:
    b = CircuitBreaker("chat", cooldown=30)
    for _ in range(4):
        b.before_call()
        b.record_failure()
    b.before_call()
    b.record_success()  # resets the consecutive counter
    for _ in range(4):
        b.before_call()
        b.record_failure()
    assert b.state == "CLOSED"
    b.before_call()
    b.record_failure()  # 5th consecutive
    assert b.state == "OPEN"
    with pytest.raises(BreakerOpen):
        b.before_call()


def test_failure_classification() -> None:
    assert counted_failure(WorkersAIError("chat HTTP 500", status=500))
    assert counted_failure(WorkersAIError("chat HTTP 503", status=503))
    assert counted_failure(TimeoutError("read timeout"))
    assert counted_failure(ConnectionError("connection refused"))
    assert counted_failure(WorkersAIError("stream ended without [DONE]"))
    assert not counted_failure(WorkersAIError("chat HTTP 429", status=429))
    assert not counted_failure(WorkersAIError("chat HTTP 400", status=400))


def test_429_only_never_opens() -> None:
    b = CircuitBreaker("chat", cooldown=30)
    for _ in range(20):
        b.before_call()
        b.record_ignored()
    assert b.state == "CLOSED"
    b.before_call()  # still callable


def test_error_ratio_needs_min_sample_10() -> None:
    b = CircuitBreaker("chat", cooldown=30)
    # 9 requests, 6 errors (>50%) but below the min sample -> stays CLOSED.
    for i in range(9):
        b.before_call()
        if i % 3:
            b.record_failure()
        else:
            b.record_success()
    assert b.state == "CLOSED"
    b.before_call()
    b.record_failure()  # 10th: 7/10 > 50% -> OPEN
    assert b.state == "OPEN"


def test_half_open_probe_success_closes_failure_reopens() -> None:
    b = CircuitBreaker("chat", cooldown=0.05)
    _fail_five(b)
    assert b.state == "OPEN"
    with pytest.raises(BreakerOpen):
        b.before_call()
    time.sleep(0.06)
    b.before_call()  # lazy probe on the next request after the cooldown
    assert b.state == "HALF_OPEN"
    with pytest.raises(BreakerOpen):
        b.before_call()  # one probe at a time
    b.record_success()
    assert b.state == "CLOSED"
    _fail_five(b)
    time.sleep(0.06)
    b.before_call()
    b.record_failure()  # failed probe reopens, cooldown restarts
    assert b.state == "OPEN"
    with pytest.raises(BreakerOpen):
        b.before_call()


def test_transitions_logged(capsys: pytest.CaptureFixture[str]) -> None:
    b = CircuitBreaker("chat", cooldown=30)
    _fail_five(b)
    out = capsys.readouterr().out
    assert "breaker_transition" in out
    assert '"to": "OPEN"' in out


class _FailingChat:
    def __init__(self) -> None:
        self.calls = 0
        self.fail = True

    def stream(
        self, messages: Sequence[dict[str, str]], model: str, max_tokens: int
    ) -> Iterator[str]:
        self.calls += 1
        if self.fail:
            raise WorkersAIError("chat HTTP 500", status=500)
        yield "ok"


def test_guarded_chat_fail_fast_no_upstream_call() -> None:
    inner = _FailingChat()
    b = CircuitBreaker("chat", cooldown=30)
    chat = GuardedChat(inner, b)
    for _ in range(5):
        with pytest.raises(WorkersAIError):
            list(chat.stream([], "m", 600))
    assert b.state == "OPEN"
    calls = inner.calls
    with pytest.raises(BreakerOpen):
        list(chat.stream([], "m", 600))
    assert inner.calls == calls, "OPEN must not reach the upstream"
    inner.fail = False
    with pytest.raises(BreakerOpen):
        list(chat.stream([], "m", 600))  # still within the cooldown


class _FailingEmbedder:
    def __init__(self) -> None:
        self.calls = 0

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        self.calls += 1
        raise WorkersAIError("embed HTTP 500", status=500)


def test_guarded_embedder_open_fail_fast() -> None:
    inner = _FailingEmbedder()
    b = CircuitBreaker("embeddings", cooldown=30)
    emb = GuardedEmbedder(inner, b)
    for _ in range(5):
        with pytest.raises(WorkersAIError):
            emb.embed(["q"])
    assert b.state == "OPEN"
    with pytest.raises(BreakerOpen):
        emb.embed(["q"])
    assert inner.calls == 5
