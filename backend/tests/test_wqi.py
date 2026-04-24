"""Unit tests for WQI computation."""
import pytest

from app.domain.wqi import WQIClass, compute_wqi


def test_ideal_values_are_safe():
    result = compute_wqi(ph=7.2, turbidity=0.5, tds=180, temperature=20)
    assert result.classification == WQIClass.SAFE
    assert result.wqi >= 80


def test_unsafe_turbidity_lowers_wqi():
    result = compute_wqi(ph=7.2, turbidity=20.0, tds=180, temperature=20)
    assert result.wqi < 80


def test_very_bad_values_are_unsafe():
    result = compute_wqi(ph=4.0, turbidity=25.0, tds=900, temperature=40)
    assert result.classification == WQIClass.UNSAFE
    assert result.wqi < 50


def test_moderate_classification():
    result = compute_wqi(ph=6.3, turbidity=4.0, tds=420, temperature=27)
    assert result.classification in (WQIClass.MODERATE, WQIClass.UNSAFE)


def test_wqi_in_range():
    for ph, turb, tds, temp in [
        (7.0, 0.5, 200, 20),
        (5.0, 10.0, 700, 35),
        (9.5, 20.0, 900, 40),
    ]:
        result = compute_wqi(ph, turb, tds, temp)
        assert 0 <= result.wqi <= 100


def test_top_factors_returned():
    result = compute_wqi(ph=7.2, turbidity=20.0, tds=180, temperature=20)
    assert len(result.top_factors) >= 1
    assert "Turbidity" in result.top_factors


def test_weights_sum_to_one():
    from app.domain.parameters import DEFAULT_SPECS
    total = sum(s.weight for s in DEFAULT_SPECS.values())
    assert abs(total - 1.0) < 0.001
