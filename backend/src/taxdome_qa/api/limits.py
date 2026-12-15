"""Load limits (task 9, R6.S1): global token bucket + in-flight semaphore.

The bucket (2 rps, burst 20) is checked on the event loop only (async chat
route), so it needs no lock. The asyncio.Semaphore(20) caps in-flight requests
including the SSE stream; the route releases it when the stream ends. Over
either limit -> 429 + Retry-After. The deployed k6 ramp measurement
(R6.S2/R5.S5) locks at Checkpoint 13-14; this is the local rate logic.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable

MAX_IN_FLIGHT = 20
RATE = 2.0  # tokens per second (Q1: <=2 rps sustained)
BURST = 20  # token capacity (Q1: burst 20)


class TokenBucket:
    def __init__(
        self,
        rate: float = RATE,
        burst: int = BURST,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.rate = rate
        self.burst = burst
        self._clock = clock
        self._tokens = float(burst)
        self._updated = clock()

    def try_acquire(self) -> bool:
        now = self._clock()
        self._tokens = min(self.burst, self._tokens + (now - self._updated) * self.rate)
        self._updated = now
        if self._tokens >= 1.0:
            self._tokens -= 1.0
            return True
        return False

    def retry_after(self) -> int:
        """Whole seconds until one token is available (>=1)."""
        return max(1, math.ceil((1.0 - self._tokens) / self.rate))
