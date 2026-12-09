"""Chapter 2 checks. Run: python -m pytest missions/02-docking-control

These fail on the starter on purpose. Repair station/systems/docking_control.py
and station/systems/docking_policy.py with Copilot until they pass, then
reload the game. Do not edit these tests or fixtures/docking.json.
"""

import copy
import json

import pytest

from missions._support import ROOT, load_system

docking = load_system("docking_control")
assign_docks = docking.assign_docks
can_dock = docking.can_dock


def ship(ident, size):
    return {"id": ident, "size": size}


def dock(ident, capacity, online=True):
    return {"id": ident, "capacity": capacity, "online": online}


def test_station_scenario_matches_expected_assignments():
    scenario = json.loads((ROOT / "fixtures" / "docking.json").read_text(encoding="utf-8"))
    assert assign_docks(scenario["ships"], scenario["docks"]) == scenario["expected"]


def test_policy_accepts_exact_fit_and_rejects_offline_or_too_small_docks():
    assert can_dock(ship("S", 3), dock("D", 3)) is True
    assert can_dock(ship("S", 3), dock("D", 2)) is False
    assert can_dock(ship("S", 1), dock("D", 9, online=False)) is False


def test_input_order_does_not_change_the_result():
    ships = [ship("S-c", 1), ship("S-a", 1), ship("S-b", 1)]
    docks = [dock("D-2", 1), dock("D-3", 1), dock("D-1", 1)]
    expected = {
        "assignments": [{"ship": "S-a", "dock": "D-1"}, {"ship": "S-b", "dock": "D-2"}, {"ship": "S-c", "dock": "D-3"}],
        "waiting": [],
    }
    assert assign_docks(ships, docks) == expected
    assert assign_docks(list(reversed(ships)), list(reversed(docks))) == expected


def test_each_dock_takes_one_ship_and_the_rest_wait():
    result = assign_docks([ship("S-1", 2), ship("S-2", 2), ship("S-3", 2)], [dock("D-1", 5)])
    assert result == {"assignments": [{"ship": "S-1", "dock": "D-1"}], "waiting": ["S-2", "S-3"]}


def test_all_docks_offline_means_everyone_waits():
    result = assign_docks([ship("S-1", 1), ship("S-2", 1)], [dock("D-1", 9, False), dock("D-2", 9, False)])
    assert result == {"assignments": [], "waiting": ["S-1", "S-2"]}


def test_empty_inputs_return_empty_lists():
    assert assign_docks([], []) == {"assignments": [], "waiting": []}
    assert assign_docks([], [dock("D-1", 1)]) == {"assignments": [], "waiting": []}


def test_ids_are_case_sensitive_and_extra_fields_are_ignored():
    ships = [{"id": "b", "size": 1, "crew": 3}, {"id": "B", "size": 1}]
    docks = [{"id": "d", "capacity": 1, "online": True, "bay": "north"}, dock("D", 1)]
    assert assign_docks(ships, docks) == {
        "assignments": [{"ship": "B", "dock": "D"}, {"ship": "b", "dock": "d"}],
        "waiting": [],
    }


def test_inputs_are_not_mutated():
    ships = [ship("S-2", 1), ship("S-1", 1)]
    docks = [dock("D-2", 1), dock("D-1", 1)]
    before = copy.deepcopy((ships, docks))
    assign_docks(ships, docks)
    assert (ships, docks) == before


@pytest.mark.parametrize(
    "ships, docks",
    [
        ("S-1", []),
        ([], {"id": "D-1"}),
        ([["S-1", 1]], []),
        ([ship("", 1)], []),
        ([ship(7, 1)], []),
        ([{"id": "S-1"}], []),
        ([ship("S-1", 0)], []),
        ([ship("S-1", True)], []),
        ([ship("S-1", 2.0)], []),
        ([], [dock("D-1", False)]),
        ([], [dock("D-1", 1, "yes")]),
        ([], [{"id": "D-1", "capacity": 1}]),
        ([ship("S-1", 1), ship("S-1", 2)], []),
        ([], [dock("D-1", 1), dock("D-1", 2)]),
    ],
)
def test_invalid_input_raises_value_error(ships, docks):
    with pytest.raises(ValueError):
        assign_docks(ships, docks)
