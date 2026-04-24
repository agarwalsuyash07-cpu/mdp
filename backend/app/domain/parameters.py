"""Parameter definitions, safe ranges, and normalization functions."""
from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum


class ParamName(str, Enum):
    PH = "ph"
    TURBIDITY = "turbidity"
    TDS = "tds"
    TEMPERATURE = "temperature"


@dataclass(frozen=True)
class SafeRange:
    low: float
    high: float

    def contains(self, value: float) -> bool:
        return self.low <= value <= self.high


@dataclass(frozen=True)
class ParameterSpec:
    name: ParamName
    unit: str
    safe: SafeRange
    ideal: SafeRange
    weight: float
    display_name: str
    description: str

    def normalize(self, value: float) -> float:
        """Return q ∈ [0, 100]. 100 = ideal, decays outside ideal/safe bands."""
        if self.ideal.contains(value):
            return 100.0

        if self.safe.contains(value):
            # Linear taper from 100 at ideal edge to 70 at safe edge
            dist_to_ideal = min(
                abs(value - self.ideal.low), abs(value - self.ideal.high)
            )
            if value < self.ideal.low:
                span = self.ideal.low - self.safe.low
                dist = self.ideal.low - value
            else:
                span = self.safe.high - self.ideal.high
                dist = value - self.ideal.high
            span = max(span, 1e-9)
            ratio = dist / span
            return 100.0 - 30.0 * ratio

        # Outside safe range: exponential decay toward floor of 5
        if value < self.safe.low:
            dist = self.safe.low - value
            span = max(self.safe.low, 1.0)
        else:
            dist = value - self.safe.high
            span = max(self.safe.high, 1.0)

        decay = math.exp(-dist / (span * 0.5))
        return max(5.0, 70.0 * decay)


def build_specs(
    weight_ph: float = 0.30,
    weight_turbidity: float = 0.25,
    weight_tds: float = 0.25,
    weight_temperature: float = 0.20,
    ph_safe: tuple[float, float] = (6.5, 8.5),
    ph_ideal: tuple[float, float] = (6.8, 7.5),
    turbidity_safe: tuple[float, float] = (0.0, 5.0),
    turbidity_ideal: tuple[float, float] = (0.0, 1.0),
    tds_safe: tuple[float, float] = (0.0, 500.0),
    tds_ideal: tuple[float, float] = (50.0, 300.0),
    temperature_safe: tuple[float, float] = (5.0, 30.0),
    temperature_ideal: tuple[float, float] = (15.0, 25.0),
) -> dict[ParamName, ParameterSpec]:
    return {
        ParamName.PH: ParameterSpec(
            name=ParamName.PH,
            unit="pH",
            safe=SafeRange(*ph_safe),
            ideal=SafeRange(*ph_ideal),
            weight=weight_ph,
            display_name="pH",
            description="Acidity/alkalinity of water",
        ),
        ParamName.TURBIDITY: ParameterSpec(
            name=ParamName.TURBIDITY,
            unit="NTU",
            safe=SafeRange(*turbidity_safe),
            ideal=SafeRange(*turbidity_ideal),
            weight=weight_turbidity,
            display_name="Turbidity",
            description="Cloudiness or haziness of water",
        ),
        ParamName.TDS: ParameterSpec(
            name=ParamName.TDS,
            unit="ppm",
            safe=SafeRange(*tds_safe),
            ideal=SafeRange(*tds_ideal),
            weight=weight_tds,
            display_name="TDS",
            description="Total Dissolved Solids",
        ),
        ParamName.TEMPERATURE: ParameterSpec(
            name=ParamName.TEMPERATURE,
            unit="°C",
            safe=SafeRange(*temperature_safe),
            ideal=SafeRange(*temperature_ideal),
            weight=weight_temperature,
            display_name="Temperature",
            description="Water temperature",
        ),
    }


DEFAULT_SPECS: dict[ParamName, ParameterSpec] = build_specs()
