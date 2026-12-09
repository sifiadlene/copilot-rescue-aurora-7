"""Chapter 5 checks. Run: python -m pytest missions/05-rescue-coordination

These fail on the starter on purpose. Hand the brief in
.github/ISSUE_TEMPLATE/rescue-coordination.md to Copilot, then review its
changes to station/systems/rescue_coordination.py until these pass. Do not
edit these tests or fixtures/rescue.json.
"""

import copy
import json

import pytest

from missions._support import ROOT, load_system

assign_rescues = load_system("rescue_coordination").assign_rescues


def member(ident, priority):
    return {"id": ident, "priority": priority}


def pod(ident, seats, online=True):
    return {"id": ident, "seats": seats, "online": online}


def pairs(result):
    return [(a["crew"], a["pod"]) for a in result["assignments"]]


def test_station_scenario_matches_expected_assignment():
    scenario = json.loads((ROOT / "fixtures" / "rescue.json").read_text(encoding="utf-8"))
    assert assign_rescues(scenario["crew"], scenario["pods"]) == scenario["expected"]


def test_higher_priority_crew_are_seated_first():
    result = assign_rescues([member("A", 1), member("B", 4), member("C", 2)], [pod("P", 3)])
    assert pairs(result) == [("B", "P"), ("C", "P"), ("A", "P")]
    assert result["unassigned"] == []


def test_priority_ties_go_by_ascending_case_sensitive_id():
    result = assign_rescues([member("b", 2), member("a", 2), member("B", 2)], [pod("P", 3)])
    assert [a["crew"] for a in result["assignments"]] == ["B", "a", "b"]


def test_pods_are_filled_in_ascending_id_order():
    result = assign_rescues([member("A", 3), member("B", 2), member("C", 1)], [pod("P2", 5), pod("P1", 2)])
    assert pairs(result) == [("A", "P1"), ("B", "P1"), ("C", "P2")]


def test_offline_and_zero_seat_pods_receive_no_crew():
    result = assign_rescues([member("A", 1), member("B", 1)], [pod("P1", 4, online=False), pod("P2", 0), pod("P3", 1)])
    assert result == {"assignments": [{"crew": "A", "pod": "P3"}], "unassigned": ["B"]}


def test_capacity_exhaustion_leaves_crew_unassigned_in_processing_order():
    crew = [member("Z", 0), member("A", 5), member("M", 0), member("K", 7)]
    result = assign_rescues(crew, [pod("P", 2)])
    assert result == {
        "assignments": [{"crew": "K", "pod": "P"}, {"crew": "A", "pod": "P"}],
        "unassigned": ["M", "Z"],
    }


def test_no_pod_is_ever_overfilled():
    crew = [member(f"C{i:02}", i % 3) for i in range(12)]
    pods = [pod("P1", 2), pod("P2", 3), pod("P3", 1, online=False), pod("P4", 4)]
    result = assign_rescues(crew, pods)
    used = {}
    for a in result["assignments"]:
        used[a["pod"]] = used.get(a["pod"], 0) + 1
    assert used == {"P1": 2, "P2": 3, "P4": 4}
    assert len(result["unassigned"]) == 3


def test_empty_inputs_are_normal_results():
    assert assign_rescues([], []) == {"assignments": [], "unassigned": []}
    assert assign_rescues([], [pod("P", 2)]) == {"assignments": [], "unassigned": []}
    assert assign_rescues([member("B", 1), member("A", 1)], []) == {"assignments": [], "unassigned": ["A", "B"]}


def test_extra_fields_are_ignored_and_inputs_are_not_mutated():
    crew = [dict(member("A", 2), role="pilot"), member("B", 1)]
    pods = [dict(pod("P", 1), deck=3)]
    before = copy.deepcopy((crew, pods))
    assert assign_rescues(crew, pods) == {"assignments": [{"crew": "A", "pod": "P"}], "unassigned": ["B"]}
    assert (crew, pods) == before


@pytest.mark.parametrize(
    "crew, pods",
    [
        ("A", []),
        ((member("A", 1),), []),
        ([], "P"),
        ([], None),
        ([["A", 1]], []),
        ([], [["P", 1, True]]),
        ([{"priority": 1}], []),
        ([member("", 1)], []),
        ([member(7, 1)], []),
        ([member("A", -1)], []),
        ([member("A", True)], []),
        ([member("A", 1.0)], []),
        ([member("A", "1")], []),
        ([{"id": "A"}], []),
        ([member("A", 1), member("A", 2)], []),
        ([], [pod("", 1)]),
        ([], [pod("P", -1)]),
        ([], [pod("P", True)]),
        ([], [pod("P", 2.0)]),
        ([], [pod("P", 1, online=1)]),
        ([], [pod("P", 1, online="yes")]),
        ([], [{"id": "P", "seats": 1}]),
        ([], [pod("P", 1), pod("P", 2)]),
    ],
)
def test_invalid_input_raises_value_error(crew, pods):
    with pytest.raises(ValueError):
        assign_rescues(crew, pods)
