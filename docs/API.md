# AquaLens API Reference

Base URL: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs` (Swagger UI)

---

## Health

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | System health, model status, simulation state |

---

## Readings & Streaming

| Method | Path | Description |
|--------|------|-------------|
| GET | `/readings?limit=100` | Last N readings from DB |
| GET | `/readings/stream` | SSE endpoint — `event: reading` and `event: alert` |

---

## Simulation Control

| Method | Path | Body | Description |
|--------|------|------|-------------|
| POST | `/sim/start` | — | Start simulation tick loop |
| POST | `/sim/pause` | — | Pause simulation |
| POST | `/sim/scenario` | `{scenario}` | Switch scenario: clean/industrial/sewage/rain |
| POST | `/sim/speed` | `{multiplier}` | Set tick speed (0.25–16×) |
| POST | `/sim/override` | `{parameter, value}` | Pin a parameter to a value (null to release) |
| GET | `/sim/state` | — | Current simulation state |
| GET | `/sim/scenarios` | — | List available scenarios |

---

## WQI Computation

| Method | Path | Body | Description |
|--------|------|------|-------------|
| POST | `/wqi/compute` | `{ph, turbidity, tds, temperature}` | Full WQI result with explainability + actions |

---

## ML Predictions

| Method | Path | Description |
|--------|------|-------------|
| GET | `/predict/wqi?horizon=10` | WQI forecast for N future steps |
| GET | `/predict/classify` | Classify current reading (RF model) |
| GET | `/predict/time-to-risk?horizon=20` | Steps until WQI drops below Safe |

---

## Alerts

| Method | Path | Description |
|--------|------|-------------|
| GET | `/alerts?limit=50` | Recent alerts |
| GET | `/alerts/history?date=YYYY-MM-DD` | Alert history for a date |

---

## Reports

| Method | Path | Description |
|--------|------|-------------|
| GET | `/reports/daily.pdf?date=YYYY-MM-DD` | PDF daily report |
| GET | `/reports/daily.csv?date=YYYY-MM-DD` | CSV readings export |
| GET | `/reports/alerts.csv?date=YYYY-MM-DD` | CSV alert log |

---

## What-If

| Method | Path | Body | Description |
|--------|------|------|-------------|
| POST | `/whatif/compute` | `{ph, turbidity, tds, temperature}` | WQI + explanation for hypothetical values |
| POST | `/whatif/suggest` | `{ph, turbidity, tds, temperature}` | Minimum-change suggestions to reach Safe |

---

## Configuration

| Method | Path | Body | Description |
|--------|------|------|-------------|
| GET | `/config/weights` | — | Current WQI parameter weights |
| PUT | `/config/weights` | `{ph, turbidity, tds, temperature}` | Update weights (must sum to 1.0) |
