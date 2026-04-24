"""Alert detection engine — threshold + trend rules, severity assignment."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from app.alerts.cooldown import CooldownTracker

Severity = str  # "info" | "warning" | "critical"


@dataclass(frozen=True)
class AlertEvent:
    ts: str
    rule_name: str
    severity: Severity
    message: str
    parameter: str | None
    value: float | None
    threshold: float | None


_THRESHOLD_RULES: list[dict[str, Any]] = [
    # (rule_name, param, threshold, direction, severity, cooldown)
    dict(name="ph_low_critical", param="ph", threshold=6.0, direction="below", severity="critical", cooldown=60),
    dict(name="ph_low_warning", param="ph", threshold=6.5, direction="below", severity="warning", cooldown=30),
    dict(name="ph_high_critical", param="ph", threshold=9.0, direction="above", severity="critical", cooldown=60),
    dict(name="ph_high_warning", param="ph", threshold=8.5, direction="above", severity="warning", cooldown=30),
    dict(name="turbidity_critical", param="turbidity", threshold=10.0, direction="above", severity="critical", cooldown=60),
    dict(name="turbidity_warning", param="turbidity", threshold=5.0, direction="above", severity="warning", cooldown=30),
    dict(name="tds_critical", param="tds", threshold=600.0, direction="above", severity="critical", cooldown=60),
    dict(name="tds_warning", param="tds", threshold=500.0, direction="above", severity="warning", cooldown=30),
    dict(name="temp_high_warning", param="temperature", threshold=30.0, direction="above", severity="warning", cooldown=60),
    dict(name="temp_low_warning", param="temperature", threshold=5.0, direction="below", severity="warning", cooldown=60),
    dict(name="anomaly_detected", param="is_anomaly", threshold=0.5, direction="above", severity="info", cooldown=10),
]

_TREND_RULES: list[dict[str, Any]] = [
    dict(name="wqi_rapid_drop", window_size=10, param="wqi", drop_threshold=15.0, severity="warning", cooldown=90),
    dict(name="turbidity_rising", window_size=10, param="turbidity", rise_threshold=3.0, severity="info", cooldown=60),
]


class AlertEngine:
    def __init__(self) -> None:
        self._cooldown = CooldownTracker(default_seconds=60.0)
        self._history: deque[dict[str, Any]] = deque(maxlen=300)  # rolling window for trend

    def evaluate(self, reading: dict[str, Any]) -> list[AlertEvent]:
        self._history.append(reading)
        events: list[AlertEvent] = []

        events.extend(self._check_thresholds(reading))
        events.extend(self._check_trends())

        return events

    def _check_thresholds(self, reading: dict[str, Any]) -> list[AlertEvent]:
        events: list[AlertEvent] = []
        ts = datetime.now(timezone.utc).isoformat()

        for rule in _THRESHOLD_RULES:
            name = rule["name"]
            param = rule["param"]
            threshold = rule["threshold"]
            direction = rule["direction"]
            severity = rule["severity"]
            cooldown = rule["cooldown"]

            val = reading.get(param)
            if val is None:
                continue

            triggered = (
                (direction == "above" and val > threshold)
                or (direction == "below" and val < threshold)
                or (direction == "above" and param == "is_anomaly" and bool(val))
            )

            if triggered and self._cooldown.is_ready(name, cooldown):
                self._cooldown.mark_fired(name)
                dir_word = "exceeded" if direction == "above" else "fallen below"
                msg = f"{param.upper()} has {dir_word} threshold {threshold} (current: {val:.3g})"
                if param == "is_anomaly":
                    msg = "Sensor anomaly detected in current reading."
                events.append(AlertEvent(
                    ts=ts,
                    rule_name=name,
                    severity=severity,
                    message=msg,
                    parameter=param if param != "is_anomaly" else None,
                    value=float(val) if param != "is_anomaly" else None,
                    threshold=float(threshold) if param != "is_anomaly" else None,
                ))

        return events

    def _check_trends(self) -> list[AlertEvent]:
        events: list[AlertEvent] = []
        ts = datetime.now(timezone.utc).isoformat()

        for rule in _TREND_RULES:
            name = rule["name"]
            window = rule["window_size"]
            param = rule["param"]
            cooldown = rule["cooldown"]
            severity = rule["severity"]

            if len(self._history) < window:
                continue

            recent = list(self._history)[-window:]
            vals = [r.get(param, 0) for r in recent]

            triggered = False
            msg = ""

            if "drop_threshold" in rule:
                drop = vals[0] - vals[-1]
                if drop >= rule["drop_threshold"]:
                    triggered = True
                    msg = f"WQI dropped {drop:.1f} points over last {window} readings."

            if "rise_threshold" in rule:
                rise = vals[-1] - vals[0]
                if rise >= rule["rise_threshold"]:
                    triggered = True
                    msg = f"{param.capitalize()} rising trend: +{rise:.2f} over last {window} readings."

            if triggered and self._cooldown.is_ready(name, cooldown):
                self._cooldown.mark_fired(name)
                events.append(AlertEvent(
                    ts=ts,
                    rule_name=name,
                    severity=severity,
                    message=msg,
                    parameter=param,
                    value=None,
                    threshold=None,
                ))

        return events


_engine_instance = AlertEngine()


def get_alert_engine() -> AlertEngine:
    return _engine_instance
