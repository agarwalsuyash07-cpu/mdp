from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.storage.db import Base


class ReadingORM(Base):
    __tablename__ = "readings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    ph: Mapped[float] = mapped_column(Float)
    turbidity: Mapped[float] = mapped_column(Float)
    tds: Mapped[float] = mapped_column(Float)
    temperature: Mapped[float] = mapped_column(Float)
    wqi: Mapped[float] = mapped_column(Float)
    classification: Mapped[str] = mapped_column(String(16))
    scenario: Mapped[str] = mapped_column(String(32), default="clean")
    is_anomaly: Mapped[bool] = mapped_column(Integer, default=0)


class AlertORM(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
    rule_name: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(16))
    message: Mapped[str] = mapped_column(Text)
    parameter: Mapped[str | None] = mapped_column(String(32), nullable=True)
    value: Mapped[float | None] = mapped_column(Float, nullable=True)
    threshold: Mapped[float | None] = mapped_column(Float, nullable=True)
    acknowledged: Mapped[bool] = mapped_column(Integer, default=0)
