"""Explainability layer — turns WQI scores into structured insight + natural language."""
from __future__ import annotations

from dataclasses import dataclass

from app.domain.parameters import DEFAULT_SPECS, ParamName, ParameterSpec
from app.domain.wqi import WQIClass, WQIResult


@dataclass(frozen=True)
class ContributionDetail:
    parameter: str
    display_name: str
    unit: str
    value: float
    q: float
    weight: float
    contribution_pct: float  # share of total weighted_q
    penalty_pct: float       # share of total penalty
    band: str


@dataclass(frozen=True)
class Explanation:
    narrative: str
    contributions: list[ContributionDetail]
    dominant_issue: str | None


def explain(
    result: WQIResult,
    specs: dict[ParamName, ParameterSpec] | None = None,
) -> Explanation:
    if specs is None:
        specs = DEFAULT_SPECS

    total_wq = max(sum(s.weighted_q for s in result.scores), 1e-9)
    total_penalty = max(sum(s.penalty for s in result.scores), 1e-9)

    contributions: list[ContributionDetail] = []
    for s in result.scores:
        spec = specs[s.name]
        contributions.append(
            ContributionDetail(
                parameter=s.name.value,
                display_name=spec.display_name,
                unit=spec.unit,
                value=s.value,
                q=s.q,
                weight=s.weight,
                contribution_pct=round(100.0 * s.weighted_q / total_wq, 1),
                penalty_pct=round(100.0 * s.penalty / total_penalty, 1),
                band=s.band,
            )
        )

    # Sort by penalty descending for narrative building
    by_penalty = sorted(contributions, key=lambda c: c.penalty_pct, reverse=True)
    unsafe_contribs = [c for c in by_penalty if c.band == "unsafe"]
    dominant_issue = unsafe_contribs[0].display_name if unsafe_contribs else None

    narrative = _build_narrative(result, by_penalty)
    return Explanation(narrative=narrative, contributions=contributions, dominant_issue=dominant_issue)


def _build_narrative(result: WQIResult, by_penalty: list[ContributionDetail]) -> str:
    cls = result.classification
    wqi = result.wqi

    if cls == WQIClass.SAFE:
        return (
            f"Water quality is Safe (WQI {wqi:.1f}). "
            "All parameters are within acceptable ranges. No immediate action required."
        )

    top = [c for c in by_penalty if c.band in ("unsafe", "safe")][:2]
    if not top:
        return f"Water quality is {cls.value} (WQI {wqi:.1f})."

    parts = []
    for c in top:
        if c.band == "unsafe":
            parts.append(
                f"{c.display_name} ({c.value:.2f} {c.unit}, {c.penalty_pct:.0f}% of penalty)"
            )

    if not parts:
        parts = [f"{c.display_name} ({c.penalty_pct:.0f}% of penalty)" for c in top]

    factors_str = " and ".join(parts)
    safe_params = [c.display_name for c in by_penalty if c.band == "ideal"]

    narrative = (
        f"Water is {cls.value} (WQI {wqi:.1f}). "
        f"Primary drivers: {factors_str}."
    )
    if safe_params:
        narrative += f" {', '.join(safe_params)} {'is' if len(safe_params)==1 else 'are'} within ideal range."

    return narrative
