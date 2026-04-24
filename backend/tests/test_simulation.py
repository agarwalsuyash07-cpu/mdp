"""Unit tests for simulation engine and noise generator."""
import random

import pytest

from app.simulation.noise import generate_value, maybe_anomaly
from app.simulation.scenarios import SCENARIOS, ParamProfile


def _sample_profile() -> ParamProfile:
    return ParamProfile(base=7.0, amplitude=0.2, period_s=300, noise_std=0.05, drift_rate=0.0)


def test_generate_value_near_base():
    profile = _sample_profile()
    rng = random.Random(42)
    for _ in range(100):
        v = generate_value(profile, t=0, rng=rng)
        assert 6.0 < v < 8.0


def test_override_pins_value():
    profile = _sample_profile()
    rng = random.Random(0)
    for _ in range(50):
        v = generate_value(profile, t=0, rng=rng, override=9.0, override_noise_std=0.01)
        assert abs(v - 9.0) < 0.1


def test_anomaly_produces_spike():
    profile = _sample_profile()
    rng = random.Random(1)
    normal = [generate_value(profile, t=0, rng=rng) for _ in range(200)]
    anomalous = [generate_value(profile, t=0, rng=rng, anomaly=True) for _ in range(200)]
    spread_normal = max(normal) - min(normal)
    spread_anomaly = max(anomalous) - min(anomalous)
    assert spread_anomaly > spread_normal


def test_all_scenarios_have_4_params():
    for name, sc in SCENARIOS.items():
        assert hasattr(sc, "ph")
        assert hasattr(sc, "turbidity")
        assert hasattr(sc, "tds")
        assert hasattr(sc, "temperature")


def test_maybe_anomaly_probability():
    rng = random.Random(99)
    hits = sum(1 for _ in range(1000) if maybe_anomaly(0.1, rng))
    assert 50 < hits < 200  # ~10% ± slack
