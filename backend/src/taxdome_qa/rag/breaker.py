"""Per-upstream circuit breakers (task 8, R12.S1, D019/D020).

CLOSED -> OPEN on 5 consecutive counted failures OR >50% errors over >=10
requests in a 30 s window. Counted = 5xx/timeout/connection; 429 capacity is
EXCLUDED (it triggers the R5.S6 fallback retry, not the breaker). OPEN fails
fast; after BREAKER_COOLDOWN_SECONDS (default 30) the next request runs a lazy
HALF_OPEN probe (one at a time, carrying that turn's trace); success closes,
failure reopens. Transitions are logged to stdout and spanned: the pipeline
flushes pending transition spans after the turn's Trace row is written.
"""

from __future__ import annotations

import json
import os
import threading
import time
import uuid
from collections import deque
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from typing import Any, TypeVar

from taxdome_qa.ports import ChatModel, Embedder
from taxdome_qa.store.d1 import D1Store

CONSECUTIVE_LIMIT = 5
WINDOW_SECONDS = 30.0
MIN_SAMPLE = 10
ERROR_RATIO = 0.5
DEFAULT_COOLDOWN = 30.0
MAX_PENDING_SPANS = 100

T = TypeVar("T")


class BreakerOpen(RuntimeError):
    """Fail-fast: the upstream breaker is OPEN (no upstream call was made)."""


def counted_failure(exc: BaseException) -> bool:
    """5xx/timeout/connection count; 429 and other 4xx are capacity/client errors."""
    status = getattr(exc, "status", None)
    return not (isinstance(status, int) and 400 <= status < 500)


class CircuitBreaker:
    """Thread-safe state machine (calls arrive from the FastAPI threadpool)."""

    def __init__(self, name: str, cooldown: float | None = None) -> None:
        self.name = name
        self.cooldown = (
            cooldown
            if cooldown is not None
            else float(os.environ.get("BREAKER_COOLDOWN_SECONDS", DEFAULT_COOLDOWN))
        )
        self.state = "CLOSED"
        self.pending_spans: list[dict[str, Any]] = []
        self._lock = threading.Lock()
        self._consecutive = 0
        self._window: deque[tuple[float, bool]] = deque()
        self._opened_at = 0.0
        self._probe_in_flight = False

    def before_call(self) -> None:
        """Gate an upstream call; raises BreakerOpen to fail fast."""
        with self._lock:
            now = time.monotonic()
            if self.state == "OPEN":
                if now - self._opened_at < self.cooldown:
                    raise BreakerOpen(f"{self.name} breaker OPEN (fail fast)")
                self._transition("HALF_OPEN", now)
            if self.state == "HALF_OPEN" and self._probe_in_flight:
                raise BreakerOpen(f"{self.name} breaker HALF_OPEN probe in flight")
            if self.state == "HALF_OPEN":
                self._probe_in_flight = True

    def record_success(self) -> None:
        with self._lock:
            now = time.monotonic()
            self._probe_in_flight = False
            if self.state == "HALF_OPEN":
                self._transition("CLOSED", now)
            self._consecutive = 0
            self._window.append((now, False))
            self._trim(now)

    def record_failure(self) -> None:
        with self._lock:
            now = time.monotonic()
            self._probe_in_flight = False
            if self.state == "HALF_OPEN":
                self._open(now)
                return
            self._consecutive += 1
            self._window.append((now, True))
            self._trim(now)
            if self.state == "CLOSED" and (
                self._consecutive >= CONSECUTIVE_LIMIT or self._ratio_tripped()
            ):
                self._open(now)

    def record_ignored(self) -> None:
        """429/other 4xx/consumer abandonment: no health signal either way."""
        with self._lock:
            self._probe_in_flight = False

    # ----------------------------------------------------- internals (locked)
    def _trim(self, now: float) -> None:
        while self._window and now - self._window[0][0] > WINDOW_SECONDS:
            self._window.popleft()

    def _ratio_tripped(self) -> bool:
        if len(self._window) < MIN_SAMPLE:
            return False
        errors = sum(1 for _, is_err in self._window if is_err)
        return errors / len(self._window) > ERROR_RATIO

    def _open(self, now: float) -> None:
        self._transition("OPEN", now)
        self._opened_at = now
        self._consecutive = 0
        self._window.clear()

    def _transition(self, to: str, now: float) -> None:
        attrs = {"upstream": self.name, "from": self.state, "to": to}
        self.state = to
        if to == "CLOSED":
            self._consecutive = 0
            self._window.clear()
        print(json.dumps({"event": "breaker_transition", **attrs}), flush=True)
        self.pending_spans.append({"name": "breaker", "at": now, "attrs": attrs})
        if len(self.pending_spans) > MAX_PENDING_SPANS:
            del self.pending_spans[: len(self.pending_spans) - MAX_PENDING_SPANS]


@dataclass
class Breakers:
    """The three per-upstream breakers; chat is shared by primary AND fallback."""

    chat: CircuitBreaker
    embeddings: CircuitBreaker
    d1: CircuitBreaker

    def drain_spans(self, trace_id: str, t0: float) -> list[dict[str, Any]]:
        """Pending transition spans attached to this turn's trace (best-effort)."""
        spans: list[dict[str, Any]] = []
        for breaker in (self.chat, self.embeddings, self.d1):
            with breaker._lock:
                pending, breaker.pending_spans = breaker.pending_spans, []
            for tr in pending:
                spans.append(
                    {
                        "id": uuid.uuid4().hex,
                        "trace_id": trace_id,
                        "name": "breaker",
                        "start_ms": max(0, int((tr["at"] - t0) * 1000)),
                        "duration_ms": 0,
                        "attrs_json": json.dumps(tr["attrs"]),
                        "status": "ok",
                    }
                )
        return spans


class GuardedChat:
    """ChatModel wrapper: one shared 'chat' breaker for primary AND fallback."""

    def __init__(self, inner: ChatModel, breaker: CircuitBreaker) -> None:
        self._inner = inner
        self._breaker = breaker

    def stream(
        self, messages: Sequence[dict[str, str]], model: str, max_tokens: int
    ) -> Iterator[str]:
        self._breaker.before_call()
        outcome = "abandoned"
        try:
            yield from self._inner.stream(messages, model, max_tokens)
            outcome = "success"
        except Exception as exc:
            outcome = "failure" if counted_failure(exc) else "ignored"
            raise
        finally:
            if outcome == "success":
                self._breaker.record_success()
            elif outcome == "failure":
                self._breaker.record_failure()
            else:
                # Consumer stopped early (token cap / disconnect): no health signal.
                self._breaker.record_ignored()


class GuardedEmbedder:
    """Embedder wrapper: embeddings OPEN -> the caller surfaces an SSE error."""

    def __init__(self, inner: Embedder, breaker: CircuitBreaker) -> None:
        self._inner = inner
        self._breaker = breaker

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        self._breaker.before_call()
        try:
            result = self._inner.embed(texts)
        except Exception as exc:
            if counted_failure(exc):
                self._breaker.record_failure()
            else:
                self._breaker.record_ignored()
            raise
        self._breaker.record_success()
        return result


class GuardedStore:
    """TurnStore + EventStore wrapper: D1 breaker with best-effort semantics.

    Failures are recorded and re-raised; callers degrade (route session prep)
    or stay best-effort (post-done writes). OPEN fails fast with BreakerOpen.
    """

    def __init__(self, inner: D1Store, breaker: CircuitBreaker) -> None:
        self._inner = inner
        self._breaker = breaker

    def _call(self, fn: Callable[..., T], *args: Any) -> T:
        self._breaker.before_call()
        try:
            result = fn(*args)
        except Exception as exc:
            if counted_failure(exc):
                self._breaker.record_failure()
            else:
                self._breaker.record_ignored()
            raise
        self._breaker.record_success()
        return result

    def get_session(self, session_id: str) -> dict[str, Any] | None:
        return self._call(self._inner.get_session, session_id)

    def create_session(self, session_id: str, agent_id: str) -> None:
        self._call(self._inner.create_session, session_id, agent_id)

    def admit_turn(self, session_id: str, agent_id: str) -> str:
        return self._call(self._inner.admit_turn, session_id, agent_id)

    def get_turns(self, session_id: str) -> list[dict[str, Any]]:
        return self._call(self._inner.get_turns, session_id)

    def append_turn(self, session_id: str, turn: dict[str, Any]) -> None:
        self._call(self._inner.append_turn, session_id, turn)

    def get_trace(self, trace_id: str) -> dict[str, Any] | None:
        return self._call(self._inner.get_trace, trace_id)

    def record_trace(self, trace: dict[str, Any]) -> None:
        self._call(self._inner.record_trace, trace)

    def record_span(self, span: dict[str, Any]) -> None:
        self._call(self._inner.record_span, span)

    def add_feedback(self, feedback: dict[str, Any]) -> str:
        return self._call(self._inner.add_feedback, feedback)

    def add_event(self, event: dict[str, Any]) -> None:
        self._call(self._inner.add_event, event)

    def mtd_spend(self) -> int:
        return self._call(self._inner.mtd_spend)
