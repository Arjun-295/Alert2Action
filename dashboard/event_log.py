"""
ACOD — Dashboard Event Log
=============================
Thread-safe in-memory store for recent pipeline events.
Provides the data backing for the real-time monitoring UI
and WebSocket broadcasts.
"""

import asyncio
import json
from collections import deque
from typing import Optional

from config.settings import DASHBOARD_MAX_EVENTS
from utils.logger import get_logger

log = get_logger(__name__)


class EventLog:
    """
    Fixed-size ring buffer of recent pipeline events.
    Supports WebSocket subscribers for real-time push.
    """

    def __init__(self, max_events: int = DASHBOARD_MAX_EVENTS) -> None:
        self._events: deque = deque(maxlen=max_events)
        self._subscribers: list[asyncio.Queue] = []
        self._stats = {
            "total_events":     0,
            "dispatched":       0,
            "failed":           0,
            "errors":           0,
            "avg_latency_ms":   0.0,
            "_latency_sum":     0.0,
            "_latency_count":   0,
        }

    # ──────────────────────────────────────────
    #  Write
    # ──────────────────────────────────────────
    def add(self, event: dict) -> None:
        """Add an event and broadcast to all WebSocket subscribers."""
        self._events.appendleft(event)
        self._update_stats(event)

        # Non-blocking broadcast
        message = json.dumps({"type": "event", "data": event})
        dead = []
        for q in self._subscribers:
            try:
                q.put_nowait(message)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self._subscribers.remove(q)

    # ──────────────────────────────────────────
    #  Read
    # ──────────────────────────────────────────
    def get_recent(self, limit: int = 20) -> list[dict]:
        """Return the N most recent events."""
        return list(self._events)[:limit]

    def get_stats(self) -> dict:
        """Return aggregate statistics."""
        total = self._stats["total_events"]
        dispatched = self._stats["dispatched"]
        
        success_rate = (dispatched / total * 100) if total > 0 else 0
        
        return {
            "total_events":   total,
            "dispatched":     dispatched,
            "failed":         self._stats["failed"],
            "errors":         self._stats["errors"],
            "avg_latency_ms": round(self._stats["avg_latency_ms"], 1),
            "success_rate":   round(success_rate, 1),
        }

    # ──────────────────────────────────────────
    #  WebSocket Subscription
    # ──────────────────────────────────────────
    def subscribe(self) -> asyncio.Queue:
        """Create a new subscriber queue for WebSocket push."""
        q: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._subscribers.append(q)
        log.info(f"Dashboard subscriber connected  │  total={len(self._subscribers)}")
        return q

    def unsubscribe(self, q: asyncio.Queue) -> None:
        """Remove a subscriber queue."""
        if q in self._subscribers:
            self._subscribers.remove(q)
        log.info(f"Dashboard subscriber disconnected  │  total={len(self._subscribers)}")

    # ──────────────────────────────────────────
    #  Internal
    # ──────────────────────────────────────────
    def _update_stats(self, event: dict) -> None:
        self._stats["total_events"] += 1

        status = event.get("status", "")
        if status == "dispatched":
            self._stats["dispatched"] += 1
        elif status == "dispatch_failed":
            self._stats["failed"] += 1
        elif status in ("error", "validation_error"):
            self._stats["errors"] += 1

        latency = event.get("latency_ms", 0)
        if latency > 0:
            self._stats["_latency_sum"] += latency
            self._stats["_latency_count"] += 1
            self._stats["avg_latency_ms"] = (
                self._stats["_latency_sum"] / self._stats["_latency_count"]
            )
