"""Chapter 6 checks. Run: python -m pytest missions/06-evacuation-console

These fail on the starter on purpose. Repair
station/systems/evacuation_console.py (with Copilot CLI or in your editor)
until these pass. Do not edit these tests or fixtures/evacuation.json.
"""

import copy
import json

import pytest

from missions._support import ROOT, load_system

evaluate_evacuation = load_system("evacuation_console").evaluate_evacuation

ALL_SYSTEMS = (
    "reactor_triage",
    "docking_control",
    "thruster_controls",
    "navigation_archive",
    "rescue_coordination",
)


def online(**overrides):
    systems = {name: True for name in ALL_SYSTEMS}
    systems.update(overrides)
    return systems


@pytest.mark.parametrize(
    "case",
    json.loads((ROOT / "fixtures" / "evacuation.json").read_text(encoding="utf-8"))["scenarios"],
    ids=lambda case: case["name"],
)
def test_station_scenarios_match_expected_report(case):
    result = evaluate_evacuation(case["systems"], case["rescued"], case["required_crew"])
    assert result == case["expected"]


def test_all_systems_online_and_crew_rescued_is_ready():
    assert evaluate_evacuation(online(), ["a", "b"], ["b", "a"]) == {"ready": True, "blockers": []}


def test_false_system_is_a_blocker():
    result = evaluate_evacuation(online(thruster_controls=False), [], [])
    assert result == {"ready": False, "blockers": ["system:thruster_controls"]}


def test_missing_systems_are_blockers():
    result = evaluate_evacuation({"reactor_triage": True}, [], [])
    assert result["ready"] is False
    assert result["blockers"] == [
        "system:docking_control",
        "system:navigation_archive",
        "system:rescue_coordination",
        "system:thruster_controls",
    ]


def test_empty_inputs_report_every_system():
    result = evaluate_evacuation({}, [], [])
    assert result["blockers"] == sorted(f"system:{name}" for name in ALL_SYSTEMS)


def test_missing_required_crew_are_blockers():
    result = evaluate_evacuation(online(), ["crew-1"], ["crew-3", "crew-1", "crew-2"])
    assert result == {"ready": False, "blockers": ["crew:crew-2", "crew:crew-3"]}


def test_all_blockers_are_reported_in_one_sorted_list():
    result = evaluate_evacuation(online(rescue_coordination=False, docking_control=False), [], ["zed", "Alpha"])
    assert result["blockers"] == [
        "crew:Alpha",
        "crew:zed",
        "system:docking_control",
        "system:rescue_coordination",
    ]


def test_extra_rescued_crew_are_harmless():
    assert evaluate_evacuation(online(), ["x", "y", "z"], ["y"]) == {"ready": True, "blockers": []}


def test_crew_ids_are_case_sensitive_and_not_trimmed():
    result = evaluate_evacuation(online(), ["crew-1", " crew-2"], ["Crew-1", "crew-2"])
    assert result["blockers"] == ["crew:Crew-1", "crew:crew-2"]


def test_ready_is_true_exactly_when_blockers_is_empty():
    for systems, rescued, required in [
        (online(), [], []),
        (online(navigation_archive=False), [], []),
        (online(), [], ["a"]),
    ]:
        result = evaluate_evacuation(systems, rescued, required)
        assert result["ready"] is (result["blockers"] == [])


def test_inputs_are_not_mutated():
    systems = {"reactor_triage": True, "docking_control": False}
    rescued = ["b", "a"]
    required = ["c", "a"]
    before = copy.deepcopy((systems, rescued, required))
    evaluate_evacuation(systems, rescued, required)
    assert (systems, rescued, required) == before


@pytest.mark.parametrize(
    "systems",
    [
        {"life_support": True},
        {"Reactor_Triage": True},
        {"reactor_triage": 1},
        {"reactor_triage": "yes"},
        {"reactor_triage": None},
        [("reactor_triage", True)],
        None,
    ],
)
def test_invalid_systems_raise_value_error(systems):
    with pytest.raises(ValueError):
        evaluate_evacuation(systems, [], [])


@pytest.mark.parametrize(
    "crew",
    [None, "crew-1", ("crew-1",), {"crew-1"}, [""], [1], [None], ["crew-1", "crew-1"]],
)
@pytest.mark.parametrize("position", ["rescued", "required_crew"])
def test_invalid_crew_lists_raise_value_error(crew, position):
    args = {"rescued": [], "required_crew": []}
    args[position] = crew
    with pytest.raises(ValueError):
        evaluate_evacuation(online(), args["rescued"], args["required_crew"])
