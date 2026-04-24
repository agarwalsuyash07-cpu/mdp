"""CSV export for readings history."""
from __future__ import annotations

import csv
import io
from datetime import datetime

from app.storage.models import AlertORM, ReadingORM


def readings_to_csv(readings: list[ReadingORM]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["timestamp", "ph", "turbidity_ntu", "tds_ppm", "temperature_c",
                      "wqi", "classification", "scenario", "is_anomaly"])
    for r in readings:
        writer.writerow([
            r.ts.isoformat() if isinstance(r.ts, datetime) else r.ts,
            r.ph, r.turbidity, r.tds, r.temperature,
            r.wqi, r.classification, r.scenario, int(r.is_anomaly),
        ])
    return buf.getvalue().encode("utf-8")


def alerts_to_csv(alerts: list[AlertORM]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["timestamp", "severity", "rule_name", "message", "parameter", "value", "threshold"])
    for a in alerts:
        writer.writerow([
            a.ts.isoformat() if isinstance(a.ts, datetime) else a.ts,
            a.severity, a.rule_name, a.message,
            a.parameter or "", a.value or "", a.threshold or "",
        ])
    return buf.getvalue().encode("utf-8")
