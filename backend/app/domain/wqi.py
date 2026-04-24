"""WQI calculation engine — pure, no I/O."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.domain.parameters import DEFAULT_SPECS, ParamName, ParameterSpec


class WQIClass(str, Enum):
    SAFE = "Safe"
    MODERATE = "Moderate"
    UNSAFE = "Unsafe"


@dataclass(frozen=True)
class ParameterScore:
    name: ParamName
    value: float
    q: float          # normalized [0,100]
    weight: float
    weighted_q: float
    penalty: float    # weight * (100 - q)
    band: str         # "ideal" | "safe" | "unsafe"


@dataclass(frozen=True)
class WQIResult:
    wqi: float
    classification: WQIClass
    scores: list[ParameterScore]
    top_factors: list[str]


def _band(spec: ParameterSpec, value: float) -> str:
    if spec.ideal.contains(value):
        return "ideal"
    if spec.safe.contains(value):
        return "safe"
    return "unsafe"


def compute_wqi(
    ph: float,
    turbidity: float,
    tds: float,
    temperature: float,
    specs: dict[ParamName, ParameterSpec] | None = None,
) -> WQIResult:
    if specs is None:
        specs = DEFAULT_SPECS

    raw: dict[ParamName, float] = {
        ParamName.PH: ph,
        ParamName.TURBIDITY: turbidity,
        ParamName.TDS: tds,
        ParamName.TEMPERATURE: temperature,
    }

    scores: list[ParameterScore] = []
    for name, spec in specs.items():
        v = raw[name]
        q = spec.normalize(v)
        wq = spec.weight * q
        penalty = spec.weight * (100.0 - q)
        scores.append(
            ParameterScore(
                name=name,
                value=v,
                q=round(q, 2),
                weight=spec.weight,
                weighted_q=round(wq, 4),
                penalty=round(penalty, 4),
                band=_band(spec, v),
            )
        )

    wqi = round(sum(s.weighted_q for s in scores), 2)

    if wqi >= 80:
        cls = WQIClass.SAFE
    elif wqi >= 50:
        cls = WQIClass.MODERATE
    else:
        cls = WQIClass.UNSAFE

    # Top penalty contributors for reasoning
    by_penalty = sorted(scores, key=lambda s: s.penalty, reverse=True)
    top_factors = [
        specs[s.name].display_name
        for s in by_penalty[:2]
        if s.penalty > 1.0
    ]

    return WQIResult(
        wqi=wqi,
        classification=cls,
        scores=scores,
        top_factors=top_factors,
    )


def classify_wqi(wqi: float) -> WQIClass:
    if wqi >= 80:
        return WQIClass.SAFE
    if wqi >= 50:
        return WQIClass.MODERATE
    return WQIClass.UNSAFE
