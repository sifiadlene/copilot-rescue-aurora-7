"""Chapter 3 checks. Run: python -m pytest missions/03-thruster-controls

These fail on the starter on purpose. Ask Copilot for a plan, approve it, then
repair station/systems/thruster_controls.py until they pass. Do not edit these
tests or fixtures/thrusters.json.
"""

import copy
import json

import pytest

from missions._support import ROOT, load_system

plan_burn = load_system("thruster_controls").plan_burn

UNREACHABLE = {"pulses": [], "fuel": None, "achieved": None}


def thruster(ident, delta, fuel, max_pulses=6):
    return {"id": ident, "delta": delta, "fuel": fuel, "max_pulses": max_pulses}


def test_station_scenario_matches_expected_burn():
    scenario = json.loads((ROOT / "fixtures" / "thrusters.json").read_text(encoding="utf-8"))
    assert plan_burn(scenario["target"], scenario["thrusters"]) == scenario["expected"]


def test_cheapest_combination_wins_over_fewest_pulses():
    result = plan_burn(6, [thruster("A", 3, 2, 3), thruster("B", 2, 1, 3)])
    assert result == {"pulses": [{"thruster": "B", "count": 3}], "fuel": 3, "achieved": 6}


def test_signed_deltas_combine_to_reach_a_negative_target():
    result = plan_burn(-5, [thruster("A", 3, 1), thruster("B", -4, 1)])
    assert result == {
        "pulses": [{"thruster": "A", "count": 1}, {"thruster": "B", "count": 2}],
        "fuel": 3,
        "achieved": -5,
    }


def test_pulse_counts_never_exceed_max_pulses():
    result = plan_burn(9, [thruster("A", 3, 1, 2), thruster("B", 9, 10, 1), thruster("C", 1, 1, 0)])
    assert result == {"pulses": [{"thruster": "B", "count": 1}], "fuel": 10, "achieved": 9}


def test_unreachable_target_returns_no_plan():
    assert plan_burn(7, [thruster("A", 2, 1)]) == UNREACHABLE
    assert plan_burn(5, []) == UNREACHABLE
    worst_case = [thruster(f"T{i}", 10, 1) for i in range(4)]
    assert plan_burn(-1, worst_case) == UNREACHABLE


def test_zero_target_needs_no_burn():
    expected = {"pulses": [], "fuel": 0, "achieved": 0}
    assert plan_burn(0, []) == expected
    assert plan_burn(0, [thruster("A", 2, 1), thruster("B", -2, 1)]) == expected


def test_fuel_ties_pick_the_smallest_counts_in_case_sensitive_id_order():
    # Sorted IDs are "B", "a". Plans (B=2, a=0) and (B=0, a=3) both cost 6 fuel;
    # (0, 3) is the lexicographically smaller count tuple.
    result = plan_burn(6, [thruster("a", 2, 2, 3), thruster("B", 3, 3, 2)])
    assert result == {"pulses": [{"thruster": "a", "count": 3}], "fuel": 6, "achieved": 6}


def test_extra_fields_are_ignored_and_inputs_are_not_mutated():
    thrusters = [dict(thruster("B", 2, 1), label="aft"), thruster("A", 5, 4)]
    before = copy.deepcopy(thrusters)
    assert plan_burn(4, thrusters) == {"pulses": [{"thruster": "B", "count": 2}], "fuel": 2, "achieved": 4}
    assert thrusters == before


@pytest.mark.parametrize(
    "target, thrusters",
    [
        (41, []),
        (-41, []),
        (True, []),
        (2.0, []),
        ("3", []),
        (1, "A"),
        (1, (thruster("A", 1, 1),)),
        (1, [thruster(f"T{i}", 1, 1) for i in range(5)]),
        (1, [["A", 1, 1, 1]]),
        (1, [thruster("", 1, 1)]),
        (1, [thruster(3, 1, 1)]),
        (1, [thruster("A", 1, 1), thruster("A", 2, 1)]),
        (1, [thruster("A", 0, 1)]),
        (1, [thruster("A", 11, 1)]),
        (1, [thruster("A", -11, 1)]),
        (1, [thruster("A", True, 1)]),
        (1, [thruster("A", 1, 0)]),
        (1, [thruster("A", 1, -2)]),
        (1, [thruster("A", 1, 1.5)]),
        (1, [thruster("A", 1, 1, 7)]),
        (1, [thruster("A", 1, 1, -1)]),
        (1, [thruster("A", 1, 1, True)]),
        (1, [{"id": "A", "delta": 1, "fuel": 1}]),
    ],
)
def test_invalid_input_raises_value_error(target, thrusters):
    with pytest.raises(ValueError):
        plan_burn(target, thrusters)
