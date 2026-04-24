"""Alert endpoints."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.db import get_session
from app.storage.repository import AlertRepository

router = APIRouter(prefix="/alerts", tags=["alerts"])


def _serialize(a) -> dict:
    return {
        "id": a.id,
        "ts": a.ts.isoformat() if isinstance(a.ts, datetime) else str(a.ts),
        "severity": a.severity,
        "rule_name": a.rule_name,
        "message": a.message,
        "parameter": a.parameter,
        "value": a.value,
        "threshold": a.threshold,
        "acknowledged": bool(a.acknowledged),
    }


@router.get("")
async def get_recent_alerts(
    limit: int = Query(50, le=200),
    session: AsyncSession = Depends(get_session),
):
    repo = AlertRepository(session)
    alerts = await repo.recent(limit)
    return [_serialize(a) for a in alerts]


@router.get("/history")
async def get_alert_history(
    date: str | None = Query(None, description="YYYY-MM-DD"),
    session: AsyncSession = Depends(get_session),
):
    repo = AlertRepository(session)
    if date:
        dt = datetime.strptime(date, "%Y-%m-%d")
        alerts = await repo.for_date(dt)
    else:
        alerts = await repo.recent(200)
    return [_serialize(a) for a in alerts]
