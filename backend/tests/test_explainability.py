"""Unit tests for explainability layer."""
import pytest

from app.domain.explainability import explain
from app.domain.wqi import WQIClass, compute_wqi


def test_narrative_contains_wqi():
    result = compute_wqi(7.2, 0.5, 180, 20)
    exp = explain(result)
    assert str(int(result.wqi)) in exp.narrative or f"{result.wqi:.1f}" in exp.narrative


def test_contributions_sum_to_100():
    result = compute_wqi(5.0, 15.0, 700, 35)
    exp = explain(result)
    total_pct = sum(c.contribution_pct for c in exp.contributions)
    assert abs(total_pct - 100.0) < 1.0


def test_unsafe_has_dominant_issue():
    result = compute_wqi(4.0, 25.0, 900, 40)
    exp = explain(result)
    assert exp.dominant_issue is not None


def test_safe_narrative():
    result = compute_wqi(7.2, 0.5, 180, 20)
    exp = explain(result)
    assert "Safe" in exp.narrative
