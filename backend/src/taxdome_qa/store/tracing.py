"""Per-turn stage tracing (task 11, R7.S1): sanitize/retrieve/gate/answer/guard/store.

The pipeline records one Span per stage (name, start_ms, duration_ms, attrs,
status, created_at) and flushes them to D1 after the Trace row exists (FK
order). Spans are best-effort observability: a store failure never breaks the
answer (R5.S6). The stdout JSON trace line stays authoritative.
"""

from __future__ import annotations

import json
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

from taxdome_qa.ports import TraceStore


class TurnTracer:
    """Collects stage spans for one turn; flush after the Trace row is written."""

    def __init__(self, trace_id: str, t0: float) -> None:
        self.trace_id = trace_id
        self._t0 = t0
        self.spans: list[dict[str, Any]] = []

    def record(self, name: str, start: float, duration_ms: float, attrs: dict[str, Any],
               status: str = "ok") -> None:
        self.spans.append(
            {
                "id": uuid.uuid4().hex,
                "trace_id": self.trace_id,
                "name": name,
                "start_ms": max(0, int((start - self._t0) * 1000)),
                "duration_ms": int(duration_ms),
                "attrs_json": json.dumps(attrs),
                "status": status,
                "created_at": datetime.now(UTC).isoformat(),
            }
        )

    @contextmanager
    def span(self, name: str, **attrs: Any) -> Iterator[dict[str, Any]]:
        """Time a stage; the yielded dict can be enriched with result attributes."""
        start = time.monotonic()
        enriched = dict(attrs)
        status = "ok"
        try:
            yield enriched
        except Exception:
            status = "error"
            raise
        finally:
            self.record(name, start, (time.monotonic() - start) * 1000, enriched, status)

    def flush(self, store: TraceStore) -> None:
        """Best-effort write of every collected span (D1 down -> drop, never raise)."""
        for span in self.spans:
            try:
                store.record_span(span)
            except Exception:  # noqa: BLE001 - observability must not break delivery
                pass
        self.spans.clear()