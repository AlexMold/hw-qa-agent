"""Port interfaces for the Q&A service (scaffold stubs only)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Protocol


class Chunk:
    """Retrieved documentation chunk placeholder."""

    chunk_id: str
    article_url: str
    text: str


class Searcher(Protocol):
    def search(self, query: str, limit: int) -> Sequence[Chunk]: ...


class Embedder(Protocol):
    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]: ...


class ChatModel(Protocol):
    def complete(self, messages: Sequence[dict[str, str]]) -> str: ...


class SessionStore(Protocol):
    def get_session(self, session_id: str) -> dict[str, object] | None: ...

    def append_turn(self, session_id: str, turn: dict[str, object]) -> None: ...


class TraceStore(Protocol):
    def record_trace(self, trace: dict[str, object]) -> None: ...

    def record_span(self, span: dict[str, object]) -> None: ...


class FeedbackStore(Protocol):
    def add_feedback(self, feedback: dict[str, object]) -> str: ...


class EventStore(Protocol):
    def add_event(self, event: dict[str, object]) -> None: ...


def utcnow() -> datetime:
    """Single clock helper so stores can stay pure."""
    return datetime.now().astimezone()
