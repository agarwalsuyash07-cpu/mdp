"""Simulation control endpoints."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.simulation import engine
from app.simulation.scenarios import SCENARIOS

router = APIRouter(prefix="/sim", tags=["simulation"])


class ScenarioRequest(BaseModel):
    scenario: str


class SpeedRequest(BaseModel):
    multiplier: float


class OverrideRequest(BaseModel):
    parameter: str
    value: float | None


@router.post("/start")
async def start_simulation():
    engine.start()
    return {"status": "running", "scenario": engine.get_state().scenario_name}


@router.post("/pause")
async def pause_simulation():
    engine.pause()
    return {"status": "paused"}


@router.post("/scenario")
async def set_scenario(req: ScenarioRequest):
    if req.scenario not in SCENARIOS:
        raise HTTPException(status_code=422, detail=f"Unknown scenario: {req.scenario!r}")
    engine.set_scenario(req.scenario)
    return {"status": "ok", "scenario": req.scenario}


@router.post("/speed")
async def set_speed(req: SpeedRequest):
    engine.set_speed(req.multiplier)
    return {"multiplier": engine.get_state().speed}


@router.post("/override")
async def set_override(req: OverrideRequest):
    try:
        engine.set_override(req.parameter, req.value)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"parameter": req.parameter, "value": req.value}


@router.get("/state")
async def get_simulation_state():
    state = engine.get_state()
    sc = SCENARIOS[state.scenario_name]
    return {
        "running": state.running,
        "scenario": state.scenario_name,
        "scenario_display": sc.display_name,
        "scenario_description": sc.description,
        "speed": state.speed,
        "tick_count": state.tick_count,
        "overrides": state.overrides,
        "last_reading": state.last_reading,
    }


@router.get("/scenarios")
async def list_scenarios():
    return [
        {
            "name": sc.name,
            "display_name": sc.display_name,
            "description": sc.description,
        }
        for sc in SCENARIOS.values()
    ]
