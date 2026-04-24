"""Simulation scenario presets."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ParamProfile:
    base: float
    amplitude: float
    period_s: float   # seconds for one sine cycle
    noise_std: float
    drift_rate: float  # per second


@dataclass(frozen=True)
class Scenario:
    name: str
    display_name: str
    description: str
    ph: ParamProfile
    turbidity: ParamProfile
    tds: ParamProfile
    temperature: ParamProfile
    anomaly_prob: float


SCENARIOS: dict[str, Scenario] = {
    "clean": Scenario(
        name="clean",
        display_name="Clean Water",
        description="Ideal conditions — all parameters within optimal range.",
        ph=ParamProfile(base=7.2, amplitude=0.1, period_s=300, noise_std=0.03, drift_rate=0.0),
        turbidity=ParamProfile(base=0.5, amplitude=0.2, period_s=200, noise_std=0.05, drift_rate=0.0),
        tds=ParamProfile(base=180.0, amplitude=10.0, period_s=400, noise_std=3.0, drift_rate=0.0),
        temperature=ParamProfile(base=20.0, amplitude=1.0, period_s=600, noise_std=0.2, drift_rate=0.0),
        anomaly_prob=0.01,
    ),
    "industrial": Scenario(
        name="industrial",
        display_name="Industrial Contamination",
        description="Heavy industrial discharge: high TDS, low pH, moderate turbidity.",
        ph=ParamProfile(base=5.8, amplitude=0.4, period_s=120, noise_std=0.1, drift_rate=-0.0005),
        turbidity=ParamProfile(base=4.0, amplitude=1.5, period_s=180, noise_std=0.3, drift_rate=0.001),
        tds=ParamProfile(base=620.0, amplitude=50.0, period_s=300, noise_std=15.0, drift_rate=0.05),
        temperature=ParamProfile(base=28.0, amplitude=2.0, period_s=400, noise_std=0.5, drift_rate=0.0),
        anomaly_prob=0.05,
    ),
    "sewage": Scenario(
        name="sewage",
        display_name="Sewage Spike",
        description="Sewage intrusion: very high turbidity, high TDS, pH volatility.",
        ph=ParamProfile(base=6.0, amplitude=0.8, period_s=60, noise_std=0.2, drift_rate=0.0),
        turbidity=ParamProfile(base=12.0, amplitude=5.0, period_s=90, noise_std=1.0, drift_rate=0.01),
        tds=ParamProfile(base=580.0, amplitude=80.0, period_s=120, noise_std=20.0, drift_rate=0.02),
        temperature=ParamProfile(base=24.0, amplitude=1.0, period_s=300, noise_std=0.3, drift_rate=0.0),
        anomaly_prob=0.10,
    ),
    "rain": Scenario(
        name="rain",
        display_name="Rain Dilution",
        description="Heavy rainfall: turbidity spike, TDS dilution, temperature drop.",
        ph=ParamProfile(base=6.9, amplitude=0.3, period_s=200, noise_std=0.08, drift_rate=0.0),
        turbidity=ParamProfile(base=7.0, amplitude=3.0, period_s=150, noise_std=0.8, drift_rate=0.0),
        tds=ParamProfile(base=120.0, amplitude=20.0, period_s=250, noise_std=8.0, drift_rate=-0.01),
        temperature=ParamProfile(base=14.0, amplitude=2.0, period_s=500, noise_std=0.4, drift_rate=0.0),
        anomaly_prob=0.04,
    ),
}
