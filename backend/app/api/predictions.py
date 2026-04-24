"""ML prediction endpoints."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.ml.predictor import get_predictor
from app.storage.db import get_session
from app.storage.repository import ReadingRepository

router = APIRouter(prefix="/predict", tags=["predictions"])


@router.get("/wqi")
async def predict_wqi(
    horizon: int = Query(10, ge=1, le=60),
    session: AsyncSession = Depends(get_session),
):
    repo = ReadingRepository(session)
    recent = await repo.last_n(50)
    history = [
        {
            "ph": r.ph, "turbidity": r.turbidity, "tds": r.tds,
            "temperature": r.temperature, "wqi": r.wqi,
            "ts": r.ts.isoformat() if isinstance(r.ts, datetime) else str(r.ts),
        }
        for r in recent
    ]

    predictor = get_predictor()
    forecast = predictor.forecast_wqi(history, horizon=horizon)
    ttr = predictor.time_to_risk(forecast["points"])

    return {
        **forecast,
        "time_to_risk_steps": ttr,
        "history_length": len(history),
        "models_loaded": predictor.loaded,
    }


@router.get("/classify")
async def classify_current(session: AsyncSession = Depends(get_session)):
    repo = ReadingRepository(session)
    recent = await repo.last_n(1)
    if not recent:
        return {"error": "No readings available"}

    r = recent[0]
    predictor = get_predictor()
    result = predictor.classify(r.ph, r.turbidity, r.tds, r.temperature)
    anomaly = predictor.detect_anomaly(r.ph, r.turbidity, r.tds, r.temperature)
    return {**result, "anomaly": anomaly, "models_loaded": predictor.loaded}


@router.get("/time-to-risk")
async def time_to_risk(
    horizon: int = Query(20, ge=5, le=60),
    session: AsyncSession = Depends(get_session),
):
    repo = ReadingRepository(session)
    recent = await repo.last_n(50)
    history = [
        {"ph": r.ph, "turbidity": r.turbidity, "tds": r.tds,
         "temperature": r.temperature, "wqi": r.wqi}
        for r in recent
    ]
    predictor = get_predictor()
    forecast = predictor.forecast_wqi(history, horizon=horizon)
    ttr = predictor.time_to_risk(forecast["points"])
    last_wqi = recent[-1].wqi if recent else None
    return {
        "time_to_risk_steps": ttr,
        "forecast_points": forecast["points"],
        "current_wqi": last_wqi,
        "horizon": horizon,
    }
