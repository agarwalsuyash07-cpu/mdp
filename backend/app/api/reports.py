"""Report generation endpoints."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.reports.csv_export import alerts_to_csv, readings_to_csv
from app.reports.pdf import generate_pdf
from app.storage.db import get_session
from app.storage.repository import AlertRepository, ReadingRepository

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/daily.pdf")
async def daily_pdf(
    date: str | None = Query(None, description="YYYY-MM-DD; defaults to today"),
    session: AsyncSession = Depends(get_session),
):
    dt = datetime.strptime(date, "%Y-%m-%d") if date else datetime.now(timezone.utc)
    readings = await ReadingRepository(session).for_date(dt)
    alerts = await AlertRepository(session).for_date(dt)
    pdf_bytes = generate_pdf(readings, alerts, dt)
    filename = f"aqualens_{dt.strftime('%Y%m%d')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/daily.csv")
async def daily_csv(
    date: str | None = Query(None),
    session: AsyncSession = Depends(get_session),
):
    dt = datetime.strptime(date, "%Y-%m-%d") if date else datetime.now(timezone.utc)
    readings = await ReadingRepository(session).for_date(dt)
    csv_bytes = readings_to_csv(readings)
    filename = f"aqualens_{dt.strftime('%Y%m%d')}.csv"
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/alerts.csv")
async def alerts_csv(
    date: str | None = Query(None),
    session: AsyncSession = Depends(get_session),
):
    dt = datetime.strptime(date, "%Y-%m-%d") if date else datetime.now(timezone.utc)
    alerts = await AlertRepository(session).for_date(dt)
    csv_bytes = alerts_to_csv(alerts)
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="alerts.csv"'},
    )
