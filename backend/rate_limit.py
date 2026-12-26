"""Jednoduchý in-memory limiter četnosti zpráv (sliding window).

Stav je per proces; pro nasazení s více workery by bylo nutné sdílené
úložiště (např. Redis). Pro současný jednovláknový uvicorn proces stačí.
"""
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Tuple


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._events: Dict[Tuple[str, str, str], Deque[float]] = defaultdict(deque)

    def allow(self, key: Tuple[str, str, str], limit: int, window_seconds: float,
              now: float | None = None) -> bool:
        """True, pokud zpráva smí projít; zároveň ji započítá."""
        ts = time.monotonic() if now is None else now
        events = self._events[key]
        cutoff = ts - window_seconds
        while events and events[0] <= cutoff:
            events.popleft()
        if len(events) >= limit:
            return False
        events.append(ts)
        return True

    def reset(self) -> None:
        self._events.clear()
