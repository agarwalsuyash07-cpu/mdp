"""GET /readings and SSE /stream endpoints."""
from __future__ import annotations

import asyncio
import json
from datetime import datetime
from typing import Any, AsyncGenerator

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.simulation.pubsub import alerts_topic, readings_topic
from app.storage.db import get_session
from app.storage.repository import ReadingRepository

router = APIRouter(prefix="/readings", tags=["readings"])


@router.get("")
async def get_readings(
    limit: int = Query(100, le=1000),
    session: AsyncSession = Depends(get_session),
):
    repo = ReadingRepository(session)
    rows = await repo.last_n(limit)
    return [
        {
            "id": r.id,
            "ts": r.ts.isoformat() if isinstance(r.ts, datetime) else r.ts,
            "ph": r.ph,
            "turbidity": r.turbidity,
            "tds": r.tds,
            "temperature": r.temperature,
            "wqi": r.wqi,
            "classification": r.classification,
            "scenario": r.scenario,
            "is_anomaly": r.is_anomaly,
        }
        for r in rows
    ]


@router.get("/stream")
async def stream_readings():
    """SSE endpoint — pushes enriched readings and alert events to the browser."""

    merged: asyncio.Queue[tuple[str, dict[str, Any]]] = asyncio.Queue(maxsize=200)
    readings_q = readings_topic.subscribe(maxsize=100)
    alerts_q = alerts_topic.subscribe(maxsize=100)

    async def _forward(src: asyncio.Queue, event_type: str) -> None:
        """Pull from a source queue and drop into the merged queue."""
        while True:
            msg = await src.get()
            try:
                merged.put_nowait((event_type, msg))
            except asyncio.QueueFull:
                pass  # drop rather than block

    t1 = asyncio.create_task(_forward(readings_q, "reading"))
    t2 = asyncio.create_task(_forward(alerts_q, "alert"))

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            yield 'data: {"type":"connected"}\n\n'
            while True:
                try:
                    event_type, msg = await asyncio.wait_for(merged.get(), timeout=15.0)
                    payload = json.dumps({"type": event_type, **msg})
                    yield f"event: {event_type}\ndata: {payload}\n\n"
                except asyncio.TimeoutError:
                    # Heartbeat keeps the connection alive through proxies
                    yield "event: heartbeat\ndata: {}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            t1.cancel()
            t2.cancel()
            readings_topic.unsubscribe(readings_q)
            alerts_topic.unsubscribe(alerts_q)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
