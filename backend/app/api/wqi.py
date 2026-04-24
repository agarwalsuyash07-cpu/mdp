"""WQI compute endpoint."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.domain.decisions import Reading as DomainReading, evaluate
from app.domain.explainability import explain
from app.domain.wqi import compute_wqi

router = APIRouter(prefix="/wqi", tags=["wqi"])


class WQIRequest(BaseModel):
    ph: float
    turbidity: float
    tds: float
    temperature: float


@router.post("/compute")
async def compute(req: WQIRequest):
    result = compute_wqi(req.ph, req.turbidity, req.tds, req.temperature)
    exp = explain(result)
    actions = evaluate(DomainReading(
        ph=req.ph, turbidity=req.turbidity, tds=req.tds, temperature=req.temperature
    ))

    return {
        "wqi": result.wqi,
        "classification": result.classification.value,
        "top_factors": result.top_factors,
        "scores": [
            {
                "name": s.name.value,
                "value": s.value,
                "q": s.q,
                "weight": s.weight,
                "weighted_q": s.weighted_q,
                "penalty": s.penalty,
                "band": s.band,
            }
            for s in result.scores
        ],
        "explanation": {
            "narrative": exp.narrative,
            "dominant_issue": exp.dominant_issue,
            "contributions": [
                {
                    "parameter": c.parameter,
                    "display_name": c.display_name,
                    "unit": c.unit,
                    "value": c.value,
                    "q": c.q,
                    "weight": c.weight,
                    "contribution_pct": c.contribution_pct,
                    "penalty_pct": c.penalty_pct,
                    "band": c.band,
                }
                for c in exp.contributions
            ],
        },
        "actions": [
            {
                "name": a.name,
                "description": a.description,
                "priority": a.priority,
                "est_cost_usd": a.est_cost_usd,
                "est_efficiency": a.est_efficiency,
                "score": a.score,
            }
            for a in actions
        ],
    }
