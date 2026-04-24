"""Synthetic dataset generator for ML training."""
from __future__ import annotations

import random

import numpy as np
import pandas as pd

from app.domain.parameters import DEFAULT_SPECS, ParamName
from app.domain.wqi import compute_wqi


def generate_dataset(n_samples: int = 20_000, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)

    records = []
    for _ in range(n_samples):
        # Sample from wide distributions covering all bands
        ph = np_rng.uniform(4.5, 10.0)
        turbidity = np_rng.exponential(scale=4.0)
        turbidity = min(turbidity, 30.0)
        tds = np_rng.uniform(10.0, 800.0)
        temperature = np_rng.uniform(2.0, 38.0)

        result = compute_wqi(ph, turbidity, tds, temperature)
        # Add label noise (~2%)
        label = result.classification.value
        if rng.random() < 0.02:
            label = rng.choice(["Safe", "Moderate", "Unsafe"])

        records.append({
            "ph": ph,
            "turbidity": turbidity,
            "tds": tds,
            "temperature": temperature,
            "wqi": result.wqi,
            "label": label,
        })

    return pd.DataFrame(records)


def generate_time_series(n_steps: int = 5000, seed: int = 0) -> pd.DataFrame:
    """Generate a sequential dataset for time-series regression training."""
    from app.simulation.noise import generate_value, drift_step
    from app.simulation.scenarios import SCENARIOS

    rng = random.Random(seed)
    scenarios = list(SCENARIOS.values())
    records = []
    t = 0.0
    drift = {"ph": 0.0, "turbidity": 0.0, "tds": 0.0, "temperature": 0.0}

    sc = scenarios[0]  # start clean, switch occasionally
    for i in range(n_steps):
        if i % 500 == 0:
            sc = rng.choice(scenarios)
            drift = {"ph": 0.0, "turbidity": 0.0, "tds": 0.0, "temperature": 0.0}

        ph = generate_value(sc.ph, t, rng, drift["ph"])
        turbidity = max(0.0, generate_value(sc.turbidity, t, rng, drift["turbidity"]))
        tds = max(0.0, generate_value(sc.tds, t, rng, drift["tds"]))
        temperature = generate_value(sc.temperature, t, rng, drift["temperature"])

        for k in ("ph", "turbidity", "tds", "temperature"):
            drift[k] += drift_step(getattr(sc, k), 1.0)

        result = compute_wqi(ph, turbidity, tds, temperature)
        records.append({"t": t, "ph": ph, "turbidity": turbidity, "tds": tds,
                         "temperature": temperature, "wqi": result.wqi})
        t += 1.0

    return pd.DataFrame(records)


if __name__ == "__main__":
    df = generate_dataset()
    df.to_csv("app/ml/training_data.csv", index=False)
    print(f"Generated {len(df)} samples. Label distribution:\n{df['label'].value_counts()}")
