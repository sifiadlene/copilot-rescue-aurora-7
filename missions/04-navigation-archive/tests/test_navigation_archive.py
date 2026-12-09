"""Chapter 4 checks. Run: python -m pytest missions/04-navigation-archive

These fail on the starter on purpose. Read the archive in
fixtures/navigation.json, then repair station/systems/navigation_archive.py
until they pass. Do not edit these tests or the fixture.
"""

import copy
import json

import pytest

from missions._support import ROOT, load_system

find_route = load_system("navigation_archive").find_route

NO_ROUTE = {"path": [], "cost": None}


def corridor(source, target, cost, open=True):
    return {"source": source, "target": target, "cost": cost, "open": open}


def test_station_scenario_matches_expected_route():
    scenario = json.loads((ROOT / "fixtures" / "navigation.json").read_text(encoding="utf-8"))
    result = find_route(scenario["edges"], scenario["start"], scenario["destination"])
    assert result == scenario["expected"]


def test_lowest_total_cost_beats_fewest_corridors():
    edges = [corridor("A", "D", 10), corridor("A", "B", 2), corridor("B", "C", 2), corridor("C", "D", 2)]
    assert find_route(edges, "A", "D") == {"path": ["A", "B", "C", "D"], "cost": 6}


def test_closed_corridors_are_never_used_even_when_cheaper():
    edges = [corridor("A", "B", 1, open=False), corridor("A", "C", 3), corridor("C", "B", 3)]
    assert find_route(edges, "A", "B") == {"path": ["A", "C", "B"], "cost": 6}
    assert find_route([corridor("A", "B", 1, open=False)], "A", "B") == NO_ROUTE


def test_corridors_are_one_way():
    assert find_route([corridor("B", "A", 1)], "A", "B") == NO_ROUTE


def test_cheapest_parallel_corridor_is_chosen():
    edges = [corridor("A", "B", 7), corridor("A", "B", 2), corridor("A", "B", 4)]
    assert find_route(edges, "A", "B") == {"path": ["A", "B"], "cost": 2}


def test_cycles_do_not_stop_the_search():
    edges = [corridor("A", "B", 1), corridor("B", "A", 1), corridor("B", "C", 1), corridor("C", "B", 1)]
    assert find_route(edges, "A", "C") == {"path": ["A", "B", "C"], "cost": 2}
    assert find_route(edges, "A", "Z") == NO_ROUTE


def test_cost_ties_pick_the_lexicographically_smallest_room_list():
    edges = [corridor("S", "b", 1), corridor("b", "T", 1), corridor("S", "a", 1), corridor("a", "T", 1)]
    assert find_route(edges, "S", "T") == {"path": ["S", "a", "T"], "cost": 2}


def test_tie_break_compares_whole_lists_case_sensitively():
    # ["S", "T"] < ["S", "a", "T"] because "T" sorts before "a".
    edges = [corridor("S", "a", 1), corridor("a", "T", 1), corridor("S", "T", 2)]
    assert find_route(edges, "S", "T") == {"path": ["S", "T"], "cost": 2}


def test_tie_break_looks_past_a_shared_prefix():
    edges = [
        corridor("S", "m", 1),
        corridor("m", "y", 1),
        corridor("m", "x", 1),
        corridor("y", "T", 1),
        corridor("x", "T", 1),
    ]
    assert find_route(edges, "S", "T") == {"path": ["S", "m", "x", "T"], "cost": 3}


def test_start_equal_to_destination_is_a_zero_cost_route():
    assert find_route([], "dock", "dock") == {"path": ["dock"], "cost": 0}
    assert find_route([corridor("dock", "lab", 1), corridor("lab", "dock", 1)], "dock", "dock") == {
        "path": ["dock"],
        "cost": 0,
    }


def test_disconnected_rooms_have_no_route():
    assert find_route([], "A", "B") == NO_ROUTE
    assert find_route([corridor("A", "B", 1), corridor("C", "D", 1)], "A", "D") == NO_ROUTE


def test_ids_are_used_exactly_as_given():
    edges = [corridor("dock", "Bridge", 1), corridor("dock", " bridge", 1)]
    assert find_route(edges, "dock", "bridge") == NO_ROUTE
    assert find_route(edges, "dock", "Bridge") == {"path": ["dock", "Bridge"], "cost": 1}


def test_extra_fields_are_ignored_and_inputs_are_not_mutated():
    edges = [dict(corridor("A", "B", 2), note="main"), corridor("B", "C", 2)]
    before = copy.deepcopy(edges)
    assert find_route(edges, "A", "C") == {"path": ["A", "B", "C"], "cost": 4}
    assert edges == before


@pytest.mark.parametrize(
    "edges, start, destination",
    [
        ("A->B", "A", "B"),
        ((corridor("A", "B", 1),), "A", "B"),
        ([["A", "B", 1, True]], "A", "B"),
        ([{"source": "A", "target": "B", "cost": 1}], "A", "B"),
        ([{"source": "A", "cost": 1, "open": True}], "A", "B"),
        ([corridor("", "B", 1)], "A", "B"),
        ([corridor("A", 2, 1)], "A", "B"),
        ([corridor("A", "B", 0)], "A", "B"),
        ([corridor("A", "B", -3)], "A", "B"),
        ([corridor("A", "B", True)], "A", "B"),
        ([corridor("A", "B", 1.5)], "A", "B"),
        ([corridor("A", "B", "1")], "A", "B"),
        ([corridor("A", "B", 1, open="yes")], "A", "B"),
        ([corridor("A", "B", 1, open=1)], "A", "B"),
        ([], "", "B"),
        ([], None, "B"),
        ([], "A", 5),
        ([], "A", ""),
    ],
)
def test_invalid_input_raises_value_error(edges, start, destination):
    with pytest.raises(ValueError):
        find_route(edges, start, destination)
