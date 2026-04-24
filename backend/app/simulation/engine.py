"""Async simulation loop — emits Reading events to pub/sub."""
from __future__ import annotations

import asyncio
import random
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.config import settings
from app.simulation.noise import drift_step, generate_value, maybe_anomaly
from app.simulation.pubsub import raw_readings_topic
from app.simulation.scenarios import SCENARIOS, Scenario


@dataclass
class SimulationState:
    running: bool = False
    scenario_name: str = "clean"
    speed: float = 1.0            # tick rate multiplier
    t: float = 0.0               # simulation time (seconds)
    drift: dict[str, float] = field(default_factory=lambda: {
        "ph": 0.0, "turbidity": 0.0, "tds": 0.0, "temperature": 0.0
    })
    overrides: dict[str, float | None] = field(default_factory=lambda: {
        "ph": None, "turbidity": None, "tds": None, "temperature": None
    })
    rng: random.Random = field(default_factory=random.Random)
    tick_count: int = 0
    last_reading: dict[str, Any] | None = None


_state = SimulationState()


def get_state() -> SimulationState:
    return _state


def set_scenario(name: str) -> None:
    if name not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {name!r}")
    _state.scenario_name = name
    _state.drift = {"ph": 0.0, "turbidity": 0.0, "tds": 0.0, "temperature": 0.0}
    _state.t = 0.0


def set_speed(multiplier: float) -> None:
    _state.speed = max(0.1, min(16.0, multiplier))


def set_override(parameter: str, value: float | None) -> None:
    if parameter not in _state.overrides:
        raise ValueError(f"Unknown parameter: {parameter!r}")
    _state.overrides[parameter] = value


def start() -> None:
    _state.running = True


def pause() -> None:
    _state.running = False


def _tick(scenario: Scenario, state: SimulationState, dt: float) -> dict[str, Any]:
    state.t += dt
    is_anomaly = maybe_anomaly(scenario.anomaly_prob, state.rng)

    def gen(param_name: str, profile_attr: str) -> float:
        profile = getattr(scenario, param_name)
        drift_acc = state.drift[param_name]
        val = generate_value(
            profile=profile,
            t=state.t,
            rng=state.rng,
            drift_accum=drift_acc,
            anomaly=is_anomaly,
            override=state.overrides.get(param_name),
        )
        state.drift[param_name] += drift_step(profile, dt)
        return val

    ph = gen("ph", "ph")
    turbidity = max(0.0, gen("turbidity", "turbidity"))
    tds = max(0.0, gen("tds", "tds"))
    temperature = gen("temperature", "temperature")

    return {
        "ts": datetime.now(timezone.utc).isoformat(),
        "ph": round(ph, 3),
        "turbidity": round(turbidity, 3),
        "tds": round(tds, 2),
        "temperature": round(temperature, 2),
        "scenario": scenario.name,
        "is_anomaly": is_anomaly,
        "tick": state.tick_count,
    }


async def run_simulation_loop() -> None:
    base_interval = 1.0 / settings.sim_tick_hz

    while True:
        if not _state.running:
            await asyncio.sleep(0.1)
            continue

        scenario = SCENARIOS[_state.scenario_name]
        interval = base_interval / max(_state.speed, 0.01)

        wall_start = time.monotonic()
        reading = _tick(scenario, _state, base_interval)
        _state.tick_count += 1
        _state.last_reading = reading

        await raw_readings_topic.publish(reading)

        elapsed = time.monotonic() - wall_start
        await asyncio.sleep(max(0.0, interval - elapsed))
