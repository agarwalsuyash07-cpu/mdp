from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.storage.models import AlertORM, ReadingORM


class ReadingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def save(self, reading: ReadingORM) -> ReadingORM:
        self._s.add(reading)
        await self._s.commit()
        await self._s.refresh(reading)
        return reading

    async def last_n(self, n: int) -> list[ReadingORM]:
        result = await self._s.execute(
            select(ReadingORM).order_by(ReadingORM.ts.desc()).limit(n)
        )
        return list(reversed(result.scalars().all()))

    async def since(self, dt: datetime) -> list[ReadingORM]:
        result = await self._s.execute(
            select(ReadingORM).where(ReadingORM.ts >= dt).order_by(ReadingORM.ts.asc())
        )
        return list(result.scalars().all())

    async def for_date(self, date: datetime) -> list[ReadingORM]:
        start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        result = await self._s.execute(
            select(ReadingORM)
            .where(ReadingORM.ts >= start, ReadingORM.ts < end)
            .order_by(ReadingORM.ts.asc())
        )
        return list(result.scalars().all())

    async def last_24h(self) -> list[ReadingORM]:
        since = datetime.now(timezone.utc) - timedelta(hours=24)
        return await self.since(since)


class AlertRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._s = session

    async def save(self, alert: AlertORM) -> AlertORM:
        self._s.add(alert)
        await self._s.commit()
        await self._s.refresh(alert)
        return alert

    async def recent(self, limit: int = 50) -> list[AlertORM]:
        result = await self._s.execute(
            select(AlertORM).order_by(AlertORM.ts.desc()).limit(limit)
        )
        return list(result.scalars().all())

    async def since(self, dt: datetime) -> list[AlertORM]:
        result = await self._s.execute(
            select(AlertORM).where(AlertORM.ts >= dt).order_by(AlertORM.ts.asc())
        )
        return list(result.scalars().all())

    async def for_date(self, date: datetime) -> list[AlertORM]:
        start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        result = await self._s.execute(
            select(AlertORM)
            .where(AlertORM.ts >= start, AlertORM.ts < end)
            .order_by(AlertORM.ts.asc())
        )
        return list(result.scalars().all())
