"""Spend-cap guardrail (task 8, R12.S3, D008/D020/D024).

Reads D1 SUM(query_events.cost) month-to-date (INTEGER micro-USD) with bounded
staleness <=60 s; durable across instances/scale-to-zero because the aggregate
lives in D1, not memory. Alert at 80% of the $75 cap (logged on a fresh read);
at 100% the chat route returns 503 with a budget message. On a read failure
(D1 down / breaker OPEN) the last known value is used and requests proceed.
"""

from __future__ import annotations

import json
import threading
import time

from taxdome_qa.ports import EventStore

CAP_MICRO_USD = 75_000_000  # $75 (D008) in integer micro-USD (D024)
ALERT_RATIO = 0.8
CACHE_TTL_SECONDS = 60.0


class SpendGuard:
    def __init__(self, events: EventStore, ttl: float = CACHE_TTL_SECONDS) -> None:
        self._events = events
        self._ttl = ttl
        self._lock = threading.Lock()
        self._mtd = 0
        self._read_at: float | None = None

    def check(self) -> int:
        """Current MTD spend (micro-USD); logs the 80% budget alert on a fresh read."""
        with self._lock:
            now = time.monotonic()
            if self._read_at is None or now - self._read_at >= self._ttl:
                try:
                    self._mtd = self._events.mtd_spend()
                    self._read_at = now
                except Exception:  # noqa: BLE001 - D1 down: last known value, proceed
                    pass
                if self._mtd >= CAP_MICRO_USD * ALERT_RATIO:
                    print(
                        json.dumps(
                            {
                                "event": "spend_alert",
                                "message": "spend budget alert: MTD >= 80% of the monthly cap",
                                "mtd_micro_usd": self._mtd,
                                "cap_micro_usd": CAP_MICRO_USD,
                            }
                        ),
                        flush=True,
                    )
            return self._mtd
