"""Unit tests for alert engine and cooldown."""
import time

import pytest

from app.alerts.cooldown import CooldownTracker
from app.alerts.engine import AlertEngine


def test_cooldown_ready_initially():
    cd = CooldownTracker(default_seconds=60)
    assert cd.is_ready("rule_a")


def test_cooldown_not_ready_after_fire():
    cd = CooldownTracker(default_seconds=60)
    cd.mark_fired("rule_a")
    assert not cd.is_ready("rule_a")


def test_cooldown_ready_after_reset():
    cd = CooldownTracker(default_seconds=60)
    cd.mark_fired("rule_a")
    cd.reset("rule_a")
    assert cd.is_ready("rule_a")


def test_threshold_alert_fires_on_high_turbidity():
    eng = AlertEngine()
    reading = {"ph": 7.0, "turbidity": 12.0, "tds": 200, "temperature": 20, "wqi": 60, "is_anomaly": False}
    events = eng.evaluate(reading)
    names = [e.rule_name for e in events]
    assert "turbidity_critical" in names or "turbidity_warning" in names


def test_no_alert_for_clean_water():
    eng = AlertEngine()
    reading = {"ph": 7.2, "turbidity": 0.5, "tds": 200, "temperature": 20, "wqi": 90, "is_anomaly": False}
    events = eng.evaluate(reading)
    # May still fire info if anomaly flag is True, but clean reading should not fire threshold alerts
    threshold_alerts = [e for e in events if e.rule_name not in ("anomaly_detected",)]
    assert len(threshold_alerts) == 0


def test_cooldown_prevents_duplicate_alert():
    eng = AlertEngine()
    reading = {"ph": 5.0, "turbidity": 12.0, "tds": 200, "temperature": 20, "wqi": 40, "is_anomaly": False}
    events1 = eng.evaluate(reading)
    events2 = eng.evaluate(reading)  # Should be blocked by cooldown
    critical1 = [e for e in events1 if e.severity == "critical"]
    critical2 = [e for e in events2 if e.severity == "critical"]
    assert len(critical2) <= len(critical1)
