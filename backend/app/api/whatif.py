"""What-If scenario computation endpoints."""
from __future__ import annotations

import itertools

from fastapi import APIRouter
from pydantic import BaseModel

from app.domain.decisions import Reading as DomainReading, evaluate
from app.domain.explainability import explain
from app.domain.wqi import WQIClass, compute_wqi

router = APIRouter(prefix="/whatif", tags=["what-if"])


class WhatIfRequest(BaseModel):
    ph: float
    turbidity: float
    tds: float
    temperature: float


class SuggestRequest(BaseModel):
    ph: float
    turbidity: float
    tds: float
    temperature: float


@router.post("/compute")
async def compute_whatif(req: WhatIfRequest):
    result = compute_wqi(req.ph, req.turbidity, req.tds, req.temperature)
    exp = explain(result)
    actions = evaluate(DomainReading(ph=req.ph, turbidity=req.turbidity, tds=req.tds, temperature=req.temperature))

    return {
        "wqi": result.wqi,
        "classification": result.classification.value,
        "narrative": exp.narrative,
        "contributions": [
            {
                "parameter": c.parameter,
                "display_name": c.display_name,
                "value": c.value,
                "q": c.q,
                "band": c.band,
                "penalty_pct": c.penalty_pct,
            }
            for c in exp.contributions
        ],
        "actions": [{"name": a.name, "priority": a.priority} for a in actions[:3]],
    }


@router.post("/suggest")
async def suggest_adjustments(req: SuggestRequest):
    """Find minimum adjustments to push WQI into Safe (≥80)."""
    current = compute_wqi(req.ph, req.turbidity, req.tds, req.temperature)
    if current.classification == WQIClass.SAFE:
        return {
            "already_safe": True,
            "current_wqi": current.wqi,
            "suggestions": [],
        }

    best: dict | None = None
    best_wqi = current.wqi

    # Grid search over adjustable parameters
    ph_candidates = [req.ph, 6.8, 7.0, 7.2]
    turbidity_candidates = [req.turbidity, max(0, req.turbidity * 0.5), max(0, req.turbidity * 0.2), 0.5]
    tds_candidates = [req.tds, max(50, req.tds * 0.7), max(50, req.tds * 0.5), 200.0]
    temp_candidates = [req.temperature, 20.0, 22.0]

    for ph, turb, tds, temp in itertools.product(
        ph_candidates, turbidity_candidates, tds_candidates, temp_candidates
    ):
        r = compute_wqi(ph, turb, tds, temp)
        if r.wqi > best_wqi:
            best_wqi = r.wqi
            best = {"ph": round(ph, 3), "turbidity": round(turb, 3),
                    "tds": round(tds, 2), "temperature": round(temp, 2)}
        if best_wqi >= 80:
            break

    suggestions = []
    if best:
        for param in ("ph", "turbidity", "tds", "temperature"):
            orig = getattr(req, param)
            new_val = best[param]
            if abs(orig - new_val) > 0.01:
                suggestions.append({
                    "parameter": param,
                    "from": round(orig, 3),
                    "to": new_val,
                    "delta": round(new_val - orig, 3),
                })

    return {
        "already_safe": False,
        "current_wqi": current.wqi,
        "projected_wqi": round(best_wqi, 2),
        "achieves_safe": best_wqi >= 80,
        "suggestions": suggestions,
    }
