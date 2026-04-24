"""PDF report generation using ReportLab."""
from __future__ import annotations

import io
from datetime import datetime
from statistics import mean

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.storage.models import AlertORM, ReadingORM

_PALETTE = {
    "bg": colors.HexColor("#0B0F14"),
    "cyan": colors.HexColor("#22D3EE"),
    "green": colors.HexColor("#4ADE80"),
    "amber": colors.HexColor("#F59E0B"),
    "rose": colors.HexColor("#F43F5E"),
    "white": colors.white,
    "gray": colors.HexColor("#94A3B8"),
}


def _severity_color(sev: str) -> colors.Color:
    return {"critical": _PALETTE["rose"], "warning": _PALETTE["amber"], "info": _PALETTE["cyan"]}.get(
        sev.lower(), _PALETTE["gray"]
    )


def _wqi_color(wqi: float) -> colors.Color:
    if wqi >= 80:
        return _PALETTE["green"]
    if wqi >= 50:
        return _PALETTE["amber"]
    return _PALETTE["rose"]


def generate_pdf(
    readings: list[ReadingORM],
    alerts: list[AlertORM],
    report_date: datetime,
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title="AquaLens Daily Water Quality Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("title", fontSize=20, textColor=_PALETTE["cyan"], spaceAfter=6)
    h2_style = ParagraphStyle("h2", fontSize=13, textColor=_PALETTE["cyan"], spaceBefore=12, spaceAfter=4)
    body_style = ParagraphStyle("body", fontSize=9, textColor=colors.black, spaceAfter=4)

    story = []

    # --- Header ---
    story.append(Paragraph("AquaLens", title_style))
    story.append(Paragraph(f"Daily Water Quality Report — {report_date.strftime('%Y-%m-%d')}", body_style))
    story.append(HRFlowable(width="100%", thickness=1, color=_PALETTE["cyan"]))
    story.append(Spacer(1, 0.4 * cm))

    # --- KPIs ---
    if readings:
        wqis = [r.wqi for r in readings]
        avg_wqi = mean(wqis)
        min_wqi = min(wqis)
        max_wqi = max(wqis)
        safe_pct = 100 * sum(1 for w in wqis if w >= 80) / len(wqis)
        kpi_data = [
            ["Metric", "Value"],
            ["Total Readings", str(len(readings))],
            ["Average WQI", f"{avg_wqi:.1f}"],
            ["Min WQI", f"{min_wqi:.1f}"],
            ["Max WQI", f"{max_wqi:.1f}"],
            ["% Safe Readings", f"{safe_pct:.1f}%"],
            ["Total Alerts", str(len(alerts))],
            ["Critical Alerts", str(sum(1 for a in alerts if a.severity == "critical"))],
        ]
        story.append(Paragraph("Key Performance Indicators", h2_style))
        t = Table(kpi_data, colWidths=[8 * cm, 8 * cm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _PALETTE["cyan"]),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F0F4F8")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.4 * cm))

    # --- Worst readings ---
    if readings:
        story.append(Paragraph("5 Worst Readings", h2_style))
        worst = sorted(readings, key=lambda r: r.wqi)[:5]
        wr_data = [["Timestamp", "pH", "Turbidity", "TDS", "Temp", "WQI", "Class"]]
        for r in worst:
            ts = r.ts.strftime("%H:%M:%S") if isinstance(r.ts, datetime) else str(r.ts)
            wr_data.append([ts, f"{r.ph:.2f}", f"{r.turbidity:.2f}", f"{r.tds:.0f}",
                             f"{r.temperature:.1f}", f"{r.wqi:.1f}", r.classification])
        t2 = Table(wr_data, colWidths=[3.5*cm, 2*cm, 2.5*cm, 2*cm, 2*cm, 2*cm, 2.5*cm])
        t2.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _PALETTE["cyan"]),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(t2)
        story.append(Spacer(1, 0.4 * cm))

    # --- Alerts ---
    if alerts:
        story.append(Paragraph("Alert Log", h2_style))
        al_data = [["Time", "Severity", "Message"]]
        for a in alerts[:20]:
            ts = a.ts.strftime("%H:%M:%S") if isinstance(a.ts, datetime) else str(a.ts)
            al_data.append([ts, a.severity.upper(), a.message[:80]])
        t3 = Table(al_data, colWidths=[2.5*cm, 2.5*cm, 11.5*cm])
        t3.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), _PALETTE["cyan"]),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("PADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(t3)

    story.append(Spacer(1, 0.6 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
    story.append(Paragraph("Generated by AquaLens Water Quality Monitoring System", body_style))

    doc.build(story)
    return buf.getvalue()
