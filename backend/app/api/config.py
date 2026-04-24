"""Runtime weight configuration endpoint."""
from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, model_validator

from app.config import settings
from app.domain import parameters as params_module

router = APIRouter(prefix="/config", tags=["config"])


class WeightsRequest(BaseModel):
    ph: float
    turbidity: float
    tds: float
    temperature: float

    @model_validator(mode="after")
    def weights_sum_to_one(self) -> "WeightsRequest":
        total = self.ph + self.turbidity + self.tds + self.temperature
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Weights must sum to 1.0 (got {total:.4f})")
        return self


@router.get("/weights")
async def get_weights():
    return {
        "ph": settings.weight_ph,
        "turbidity": settings.weight_turbidity,
        "tds": settings.weight_tds,
        "temperature": settings.weight_temperature,
    }


@router.put("/weights")
async def update_weights(req: WeightsRequest):
    settings.weight_ph = req.ph
    settings.weight_turbidity = req.turbidity
    settings.weight_tds = req.tds
    settings.weight_temperature = req.temperature

    # Rebuild DEFAULT_SPECS with new weights
    new_specs = params_module.build_specs(
        weight_ph=req.ph,
        weight_turbidity=req.turbidity,
        weight_tds=req.tds,
        weight_temperature=req.temperature,
    )
    params_module.DEFAULT_SPECS.clear()
    params_module.DEFAULT_SPECS.update(new_specs)

    return {"status": "updated", "weights": {
        "ph": req.ph, "turbidity": req.turbidity,
        "tds": req.tds, "temperature": req.temperature,
    }}
