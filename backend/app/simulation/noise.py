"""Signal generation: sinusoidal + gaussian noise + drift + anomaly injection."""
from __future__ import annotations

import math
import random

from app.simulation.scenarios import ParamProfile


def generate_value(
    profile: ParamProfile,
    t: float,
    rng: random.Random,
    drift_accum: float = 0.0,
    anomaly: bool = False,
    override: float | None = None,
    override_noise_std: float | None = None,
) -> float:
    """Generate a single sensor reading for the given time `t` (seconds)."""
    if override is not None:
        std = override_noise_std if override_noise_std is not None else profile.noise_std
        return override + rng.gauss(0, std)

    base = profile.base + drift_accum
    sine = profile.amplitude * math.sin(2 * math.pi * t / max(profile.period_s, 1.0))
    noise = rng.gauss(0, profile.noise_std)

    value = base + sine + noise

    if anomaly:
        spike = rng.choice([-1, 1]) * profile.amplitude * rng.uniform(3, 6)
        value += spike

    return value


def maybe_anomaly(prob: float, rng: random.Random) -> bool:
    return rng.random() < prob


def drift_step(profile: ParamProfile, dt: float) -> float:
    return profile.drift_rate * dt
