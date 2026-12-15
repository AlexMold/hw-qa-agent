"""Port interfaces for the Q&A service (adapters implement these)."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol


@dataclass(frozen=True)
class Chunk:
    """Retrieved documentation chunk with its absolute cosine relevance."""

    chunk_id: str
    article_url: str
    title: str
    text: str
    cosine: float = 0.0


@dataclass(frozen=True)
class SearchResult:
    chunks: list[Chunk]
    # Max cosine over the WHOLE index: absolute relevance, not RRF rank (R5.S2).
    top_cosine: float


class Searcher(Protocol):
    def search(self, query: str, limit: int) -> SearchResult: ...


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]: ...


class ChatModel(Protocol):
    def stream(
        self, messages: Sequence[dict[str, str]], model: str, max_tokens: int
    ) -> Iterator[str]: ...


class SessionStore(Protocol):
    def get_session(self, session_id: str) -> dict[str, Any] | None: ...

    def create_session(self, session_id: str, agent_id: str) -> None: ...

    def admit_turn(self, session_id: str, agent_id: str) -> str:
        """Atomic cap-checked increment -> ok|not_found|forbidden|session_full|session_expired."""
        ...

    def get_turns(self, session_id: str) -> list[dict[str, Any]]: ...

    def append_turn(self, session_id: str, turn: dict[str, Any]) -> None: ...


class TraceStore(Protocol):
    def get_trace(self, trace_id: str) -> dict[str, Any] | None: ...

    def record_trace(self, trace: dict[str, Any]) -> None: ...

    def record_span(self, span: dict[str, Any]) -> None: ...


class FeedbackStore(Protocol):
    def add_feedback(self, feedback: dict[str, Any]) -> str: ...


class EventStore(Protocol):
    def add_event(self, event: dict[str, Any]) -> None: ...

    def mtd_spend(self) -> int:
        """SUM(query_events.cost) month-to-date, INTEGER micro-USD (D020/D024)."""
        ...


class TurnStore(SessionStore, TraceStore, EventStore, Protocol):
    """The store seam one pipeline turn needs: sessions/turns + traces + events."""


def utcnow() -> datetime:
    """Single clock helper so stores can stay pure. UTC (C7 fix, task 11)."""
    return datetime.now(UTC)
