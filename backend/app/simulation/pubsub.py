"""In-process async pub/sub fan-out for simulation events."""
from __future__ import annotations

import asyncio
from typing import Any


class Topic:
    """Broadcast messages to all registered async queues."""

    def __init__(self) -> None:
        self._subscribers: list[asyncio.Queue[Any]] = []

    def subscribe(self, maxsize: int = 100) -> asyncio.Queue[Any]:
        q: asyncio.Queue[Any] = asyncio.Queue(maxsize=maxsize)
        self._subscribers.append(q)
        return q

    def unsubscribe(self, q: asyncio.Queue[Any]) -> None:
        try:
            self._subscribers.remove(q)
        except ValueError:
            pass

    async def publish(self, message: Any) -> None:
        dead: list[asyncio.Queue[Any]] = []
        for q in self._subscribers:
            try:
                q.put_nowait(message)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self.unsubscribe(q)


# Raw readings from the simulation engine — only the background watcher subscribes here.
# This MUST be separate from readings_topic to prevent an infinite re-publish loop.
raw_readings_topic: Topic = Topic()

# Enriched readings (with WQI computed) — SSE clients subscribe here.
readings_topic: Topic = Topic()

# Alert events — SSE clients subscribe here.
alerts_topic: Topic = Topic()
