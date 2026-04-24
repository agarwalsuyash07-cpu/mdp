"""Standalone script to train and save all ML models."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.ml.trainer import train_all

if __name__ == "__main__":
    metrics = train_all()
    print("\n=== Training Results ===")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
    print("Models saved to app/ml/models/")
