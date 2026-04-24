"""Rule-based decision engine — returns purification action recommendations."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Reading:
    ph: float
    turbidity: float
    tds: float
    temperature: float


@dataclass(frozen=True)
class Action:
    name: str
    description: str
    priority: int          # 1 (critical) – 3 (low)
    est_cost_usd: float    # per 1000L treated
    est_efficiency: float  # 0–1
    score: float           # priority * efficiency / cost (computed)


@dataclass
class Rule:
    name: str
    trigger: Callable[[Reading], bool]
    action_name: str
    description: str
    priority: int
    est_cost_usd: float
    est_efficiency: float


_RULES: list[Rule] = [
    Rule(
        name="high_turbidity",
        trigger=lambda r: r.turbidity > 5.0,
        action_name="Sediment Filtration",
        description="Install or activate sediment filters to remove suspended particles.",
        priority=1,
        est_cost_usd=0.05,
        est_efficiency=0.90,
    ),
    Rule(
        name="very_high_turbidity",
        trigger=lambda r: r.turbidity > 15.0,
        action_name="Coagulation + Filtration",
        description="Add coagulant (alum) followed by flocculation and filtration.",
        priority=1,
        est_cost_usd=0.12,
        est_efficiency=0.97,
    ),
    Rule(
        name="low_ph",
        trigger=lambda r: r.ph < 6.5,
        action_name="Alkaline Neutralization",
        description="Dose with sodium carbonate or lime to raise pH to safe range.",
        priority=2,
        est_cost_usd=0.03,
        est_efficiency=0.95,
    ),
    Rule(
        name="high_ph",
        trigger=lambda r: r.ph > 8.5,
        action_name="Acid Neutralization",
        description="Dose with CO₂ or dilute acid to lower pH to safe range.",
        priority=2,
        est_cost_usd=0.04,
        est_efficiency=0.93,
    ),
    Rule(
        name="high_tds",
        trigger=lambda r: r.tds > 500.0,
        action_name="Reverse Osmosis",
        description="Route water through RO membrane system to reduce dissolved solids.",
        priority=1,
        est_cost_usd=0.25,
        est_efficiency=0.98,
    ),
    Rule(
        name="moderate_tds",
        trigger=lambda r: 350.0 < r.tds <= 500.0,
        action_name="Ion Exchange Softening",
        description="Use ion exchange resin to selectively remove excess dissolved salts.",
        priority=2,
        est_cost_usd=0.10,
        est_efficiency=0.80,
    ),
    Rule(
        name="high_temperature",
        trigger=lambda r: r.temperature > 30.0,
        action_name="Cooling / Aeration",
        description="Install shading, spray aeration, or chilling to reduce temperature.",
        priority=3,
        est_cost_usd=0.08,
        est_efficiency=0.70,
    ),
    Rule(
        name="low_temperature",
        trigger=lambda r: r.temperature < 5.0,
        action_name="Insulated Storage",
        description="Move water to insulated tanks to prevent freezing and maintain usability.",
        priority=3,
        est_cost_usd=0.06,
        est_efficiency=0.75,
    ),
]


def evaluate(reading: Reading) -> list[Action]:
    actions: list[Action] = []
    seen: set[str] = set()

    for rule in _RULES:
        if rule.trigger(reading) and rule.action_name not in seen:
            seen.add(rule.action_name)
            cost = max(rule.est_cost_usd, 1e-6)
            score = rule.priority * rule.est_efficiency / cost
            actions.append(
                Action(
                    name=rule.action_name,
                    description=rule.description,
                    priority=rule.priority,
                    est_cost_usd=rule.est_cost_usd,
                    est_efficiency=rule.est_efficiency,
                    score=round(score, 2),
                )
            )

    # Sort by priority (1=critical first) then score descending
    return sorted(actions, key=lambda a: (a.priority, -a.score))
