"""Train and persist ML models."""
from __future__ import annotations

import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import Ridge
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from app.ml.dataset import generate_dataset, generate_time_series

MODELS_DIR = Path(__file__).parent / "models"
FEATURES = ["ph", "turbidity", "tds", "temperature"]
LAG = 5  # lag features for time-series regression


def _build_lag_features(df: pd.DataFrame, target_col: str = "wqi", lag: int = LAG) -> tuple[np.ndarray, np.ndarray]:
    X, y = [], []
    vals = df[FEATURES + [target_col]].values
    for i in range(lag, len(vals)):
        window = vals[i - lag:i, :-1].flatten()
        X.append(window)
        y.append(vals[i, -1])
    return np.array(X, dtype=float), np.array(y, dtype=float)


def train_all(n_cls: int = 20_000, n_ts: int = 5000, seed: int = 42) -> dict[str, float]:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    metrics: dict[str, float] = {}

    # --- Classifier ---
    print("Generating classification dataset...")
    df_cls = generate_dataset(n_cls, seed)
    X = df_cls[FEATURES].values
    y = df_cls["label"].values

    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.15, random_state=seed)
    clf = RandomForestClassifier(n_estimators=150, max_depth=12, n_jobs=-1, random_state=seed)
    clf.fit(X_tr, y_tr)
    acc = accuracy_score(y_te, clf.predict(X_te))
    metrics["classifier_accuracy"] = round(acc, 4)
    print(f"Classifier accuracy: {acc:.4f}")

    with open(MODELS_DIR / "classifier.pkl", "wb") as f:
        pickle.dump(clf, f)

    # --- Time-series regressor ---
    print("Generating time-series dataset...")
    df_ts = generate_time_series(n_ts, seed)
    X_lag, y_lag = _build_lag_features(df_ts)
    X_tr2, X_te2, y_tr2, y_te2 = train_test_split(X_lag, y_lag, test_size=0.15, random_state=seed, shuffle=False)

    scaler = StandardScaler()
    X_tr2s = scaler.fit_transform(X_tr2)
    X_te2s = scaler.transform(X_te2)

    reg = Ridge(alpha=1.0)
    reg.fit(X_tr2s, y_tr2)
    mae = mean_absolute_error(y_te2, reg.predict(X_te2s))
    metrics["regressor_mae"] = round(mae, 4)
    print(f"Regressor MAE: {mae:.4f}")

    with open(MODELS_DIR / "regressor.pkl", "wb") as f:
        pickle.dump(reg, f)
    with open(MODELS_DIR / "scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)

    # --- Anomaly detector ---
    print("Training anomaly detector...")
    iso = IsolationForest(n_estimators=100, contamination=0.05, random_state=seed, n_jobs=-1)
    iso.fit(X_tr)
    with open(MODELS_DIR / "anomaly.pkl", "wb") as f:
        pickle.dump(iso, f)
    print("Anomaly detector trained.")

    return metrics


if __name__ == "__main__":
    m = train_all()
    print("Training complete:", m)
