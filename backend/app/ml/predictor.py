"""Load trained models and serve predictions."""
from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

import numpy as np

MODELS_DIR = Path(__file__).parent / "models"
FEATURES = ["ph", "turbidity", "tds", "temperature"]
LAG = 5


class Predictor:
    def __init__(self) -> None:
        self._clf = None
        self._reg = None
        self._scaler = None
        self._iso = None
        self.loaded = False

    def load(self) -> None:
        try:
            with open(MODELS_DIR / "classifier.pkl", "rb") as f:
                self._clf = pickle.load(f)
            with open(MODELS_DIR / "regressor.pkl", "rb") as f:
                self._reg = pickle.load(f)
            with open(MODELS_DIR / "scaler.pkl", "rb") as f:
                self._scaler = pickle.load(f)
            with open(MODELS_DIR / "anomaly.pkl", "rb") as f:
                self._iso = pickle.load(f)
            self.loaded = True
        except FileNotFoundError:
            self.loaded = False

    def classify(self, ph: float, turbidity: float, tds: float, temperature: float) -> dict[str, Any]:
        if not self.loaded or self._clf is None:
            return {"label": "Unknown", "probabilities": {}, "confidence": 0.0}

        x = np.array([[ph, turbidity, tds, temperature]])
        label = self._clf.predict(x)[0]
        proba = self._clf.predict_proba(x)[0]
        classes = self._clf.classes_
        return {
            "label": label,
            "probabilities": {c: round(float(p), 4) for c, p in zip(classes, proba)},
            "confidence": round(float(proba.max()), 4),
        }

    def detect_anomaly(self, ph: float, turbidity: float, tds: float, temperature: float) -> dict[str, Any]:
        if not self.loaded or self._iso is None:
            return {"is_anomaly": False, "score": 0.0}

        x = np.array([[ph, turbidity, tds, temperature]])
        pred = self._iso.predict(x)[0]          # 1=normal, -1=anomaly
        score = float(self._iso.score_samples(x)[0])
        return {"is_anomaly": bool(pred == -1), "score": round(score, 4)}

    def forecast_wqi(
        self,
        history: list[dict[str, Any]],
        horizon: int = 10,
    ) -> dict[str, Any]:
        """Forecast `horizon` future WQI steps using lag features from `history`."""
        if not self.loaded or self._reg is None or len(history) < LAG:
            # Fallback: repeat last known WQI
            last_wqi = history[-1].get("wqi", 50.0) if history else 50.0
            points = [round(last_wqi, 2)] * horizon
            return {"points": points, "confidence_band": [[p - 5, p + 5] for p in points], "horizon": horizon}

        # Build initial lag window from history tail
        tail = history[-LAG:]
        window = np.array([[r["ph"], r["turbidity"], r["tds"], r["temperature"]] for r in tail], dtype=float)

        # We use current WQIs from history for the lag target sequence
        wqi_tail = [r.get("wqi", 50.0) for r in tail]

        points: list[float] = []
        ci_band: list[list[float]] = []

        current_window = window.copy()
        for _ in range(horizon):
            lag_features = current_window.flatten().reshape(1, -1)
            lag_scaled = self._scaler.transform(lag_features)
            wqi_pred = float(self._reg.predict(lag_scaled)[0])
            wqi_pred = max(0.0, min(100.0, wqi_pred))
            points.append(round(wqi_pred, 2))

            # Use RF per-tree variance as pseudo confidence (±stddev)
            std = 4.0  # fixed band when using Ridge (no tree variance)
            ci_band.append([round(max(0, wqi_pred - std), 2), round(min(100, wqi_pred + std), 2)])

            # Shift window forward: drop oldest row, append current prediction context
            new_row = current_window[-1].copy()
            current_window = np.vstack([current_window[1:], new_row])

        return {"points": points, "confidence_band": ci_band, "horizon": horizon}

    def time_to_risk(self, forecast_points: list[float]) -> int | None:
        """Return the first forecast step index (1-based) where WQI < 80, or None."""
        for i, wqi in enumerate(forecast_points):
            if wqi < 80.0:
                return i + 1
        return None


_predictor = Predictor()


def get_predictor() -> Predictor:
    return _predictor
