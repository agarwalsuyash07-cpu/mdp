"""Unit tests for decision engine."""
import pytest

from app.domain.decisions import Reading, evaluate


def test_high_turbidity_triggers_filtration():
    r = Reading(ph=7.0, turbidity=12.0, tds=200, temperature=20)
    actions = evaluate(r)
    names = [a.name for a in actions]
    assert any("Filtration" in n for n in names)


def test_low_ph_triggers_neutralization():
    r = Reading(ph=5.5, turbidity=0.5, tds=200, temperature=20)
    actions = evaluate(r)
    names = [a.name for a in actions]
    assert any("Neutralization" in n for n in names)


def test_high_tds_triggers_ro():
    r = Reading(ph=7.0, turbidity=0.5, tds=650, temperature=20)
    actions = evaluate(r)
    names = [a.name for a in actions]
    assert "Reverse Osmosis" in names


def test_clean_water_no_actions():
    r = Reading(ph=7.2, turbidity=0.5, tds=200, temperature=20)
    actions = evaluate(r)
    assert len(actions) == 0


def test_actions_sorted_by_priority():
    r = Reading(ph=5.0, turbidity=15.0, tds=700, temperature=20)
    actions = evaluate(r)
    priorities = [a.priority for a in actions]
    assert priorities == sorted(priorities)
