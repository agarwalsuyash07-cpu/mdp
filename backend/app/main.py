"""FastAPI application entry point."""
from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.alerts.engine import get_alert_engine
from app.api import alerts, config, predictions, readings, reports, simulation, whatif, wqi
from app.config import settings
from app.domain.decisions import Reading as DomainReading
from app.domain.wqi import compute_wqi
from app.ml.predictor import get_predictor
from app.simulation import engine as sim_engine
from app.simulation.pubsub import alerts_topic, raw_readings_topic, readings_topic
from app.storage.db import AsyncSessionLocal, init_db
from app.storage.models import AlertORM, ReadingORM


async def _background_watcher() -> None:
    """Consume raw readings, enrich with WQI, persist, check alerts, forward to SSE clients.

    Subscribes ONLY to raw_readings_topic (published by the simulation engine).
    Publishes enriched readings to readings_topic (consumed by SSE clients).
    These are separate topics to prevent an infinite re-publish loop.
    """
    q = raw_readings_topic.subscribe(maxsize=200)
    alert_engine = get_alert_engine()

    try:
        while True:
            raw = await q.get()
            try:
                ph = raw["ph"]
                turbidity = raw["turbidity"]
                tds = raw["tds"]
                temperature = raw["temperature"]

                result = compute_wqi(ph, turbidity, tds, temperature)
                enriched = {
                    **raw,
                    "wqi": result.wqi,
                    "classification": result.classification.value,
                }

                async with AsyncSessionLocal() as session:
                    orm = ReadingORM(
                        ph=ph, turbidity=turbidity, tds=tds, temperature=temperature,
                        wqi=result.wqi, classification=result.classification.value,
                        scenario=raw.get("scenario", "clean"),
                        is_anomaly=raw.get("is_anomaly", False),
                    )
                    session.add(orm)

                    alert_events = alert_engine.evaluate(enriched)
                    for ev in alert_events:
                        session.add(AlertORM(
                            rule_name=ev.rule_name,
                            severity=ev.severity,
                            message=ev.message,
                            parameter=ev.parameter,
                            value=ev.value,
                            threshold=ev.threshold,
                        ))
                        await alerts_topic.publish({
                            "ts": ev.ts,
                            "rule_name": ev.rule_name,
                            "severity": ev.severity,
                            "message": ev.message,
                            "parameter": ev.parameter,
                            "value": ev.value,
                            "threshold": ev.threshold,
                        })

                    await session.commit()

                # Publish enriched reading to SSE clients (different topic from raw_readings_topic)
                await readings_topic.publish(enriched)

            except Exception:
                pass  # Don't crash the watcher on transient errors

    except asyncio.CancelledError:
        pass
    finally:
        raw_readings_topic.unsubscribe(q)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    get_predictor().load()
    sim_engine.start()

    sim_task = asyncio.create_task(sim_engine.run_simulation_loop())
    watcher_task = asyncio.create_task(_background_watcher())

    yield

    sim_task.cancel()
    watcher_task.cancel()
    try:
        await asyncio.gather(sim_task, watcher_task, return_exceptions=True)
    except Exception:
        pass


app = FastAPI(
    title="AquaLens API",
    description="IoT Water Quality Monitoring & Intelligent Decision System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(readings.router)
app.include_router(simulation.router)
app.include_router(wqi.router)
app.include_router(predictions.router)
app.include_router(alerts.router)
app.include_router(reports.router)
app.include_router(whatif.router)
app.include_router(config.router)


@app.get("/health")
async def health():
    predictor = get_predictor()
    state = sim_engine.get_state()
    return {
        "status": "ok",
        "models_loaded": predictor.loaded,
        "simulation_running": state.running,
        "scenario": state.scenario_name,
        "tick_count": state.tick_count,
    }
