# AquaLens — IoT Water Quality Monitoring & Intelligent Decision System

A production-quality, software-only water quality monitoring platform for environmental scientists and water management authorities. No hardware required — sensor data is simulated via a realistic physics-based engine.

## Quick Start

```bash
# One-shot dev launch (handles venv, deps, and ML training automatically)
bash scripts/dev.sh

# Or manually:

# 1. Backend
cd backend
python -m venv .venv && .venv/Scripts/activate  # Windows
# .venv/bin/activate on Linux/macOS
pip install -r requirements.txt
python scripts/train_models.py          # builds ML models (one-time, ~60s)
uvicorn app.main:app --reload --port 8000

# 2. Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** for the dashboard.  
Open **http://localhost:8000/docs** for the interactive API explorer.

## System Modules

| Module | Description |
|--------|-------------|
| **WQI Engine** | Weighted Water Quality Index with piecewise normalization and band classification |
| **Simulation Engine** | Real-time sinusoidal + noise + drift + anomaly generator with 4 presets |
| **Analytics Dashboard** | 12-column glass dashboard with live charts, toggleable parameter views |
| **ML Prediction** | RandomForest classifier + Ridge time-series regressor + IsolationForest anomaly detector |
| **Decision Engine** | Rule-based purification action recommender with cost/efficiency scoring |
| **Alert System** | Threshold + trend alerts with severity levels and per-rule cooldown |
| **Report Generation** | PDF daily summary + CSV export via `/reports/*` endpoints |
| **Explainability** | Contribution breakdown + natural language narrative for every WQI computation |
| **What-If Simulator** | Interactive parameter sliders + optimal-adjustment suggestion engine |

## Architecture

```
[React Dashboard] ← SSE (live readings + alerts) / REST (controls)
        ↕
[FastAPI Application]
  ├── Simulation Engine (async tick loop)
  ├── WQI Engine + Explainability (pure domain)
  ├── ML Predictor (sklearn .pkl models)
  ├── Decision Engine (rule-based)
  ├── Alert Engine (threshold + trend)
  └── Report Generator (ReportLab PDF / CSV)
        ↕
[SQLite via SQLAlchemy async]
```

## Running Tests

```bash
# Backend
cd backend
pytest tests/ -v

# Frontend
cd frontend
npm test
```

## Project Structure

```
mdp/
├── backend/
│   ├── app/
│   │   ├── domain/         # WQI, explainability, decisions (pure logic)
│   │   ├── simulation/     # Engine, scenarios, noise, pub/sub
│   │   ├── ml/             # Dataset, trainer, predictor
│   │   ├── alerts/         # Threshold/trend detection + cooldown
│   │   ├── reports/        # PDF + CSV generators
│   │   ├── storage/        # SQLite ORM + repositories
│   │   └── api/            # FastAPI routers
│   ├── scripts/
│   │   └── train_models.py
│   └── tests/
└── frontend/
    └── src/
        ├── components/     # Panels, charts, UI atoms
        ├── hooks/          # Live stream, simulation controls, what-if
        ├── state/          # Zustand store
        └── api/            # fetch client + SSE stream wrapper
```

## Tech Stack

- **Frontend**: React 18 · TypeScript · Vite · Tailwind CSS · Recharts · Zustand
- **Backend**: Python 3.11 · FastAPI · uvicorn · SQLAlchemy (async)
- **ML**: scikit-learn (RandomForest, Ridge, IsolationForest)
- **Database**: SQLite (aiosqlite)
- **Reports**: ReportLab (PDF)
- **Streaming**: Server-Sent Events (SSE)

## Simulation Scenarios

| Scenario | pH | Turbidity | TDS | Notes |
|----------|-----|-----------|-----|-------|
| Clean | 7.2 ± 0.1 | 0.5 NTU | 180 ppm | Baseline ideal |
| Industrial | 5.8 (drifting) | 4 NTU | 620 ppm | Acid + salt contamination |
| Sewage | 6.0 (volatile) | 12 NTU | 580 ppm | Biological + solid load |
| Rain | 6.9 | 7 NTU | 120 ppm | Runoff, turbidity spike |

## Regenerating ML Models

```bash
cd backend
python scripts/train_models.py
```

Expected performance: classifier accuracy ≥ 0.92, regressor MAE < 8 WQI points.
