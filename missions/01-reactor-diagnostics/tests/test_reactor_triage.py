"""Chapter 1 checks. Run: python -m pytest missions/01-reactor-diagnostics

These fail on the starter on purpose. Repair station/systems/reactor_triage.py
with Copilot until they pass, then reload the game.
"""

import json
from pathlib import Path

import pytest

from missions._support import ROOT, load_system

triage_module = load_system("reactor_triage")
triage = triage_module.triage


def test_full_reactor_log_matches_expected_diagnostics():
    lines = (ROOT / "fixtures" / "reactor.log").read_text(encoding="utf-8").splitlines()
    expected = json.loads((ROOT / "fixtures" / "reactor_expected.json").read_text(encoding="utf-8"))
    assert triage(lines) == expected


@pytest.mark.parametrize("level", ["critical", "Critical", "CRITICAL"])
def test_levels_are_case_insensitive(level):
    result = triage([f"2026-03-01T08:00:00Z {level} [plasma-valve] Containment warning"])
    assert result["counts"]["CRITICAL"] == 1
    assert result["restore_switch"] == "plasma-valve"


def test_whitespace_blank_and_comment_lines_are_not_malformed():
    lines = ["", "   ", "# comment", "   2026-03-01T08:00:00Z INFO [reactor-core] ok   "]
    result = triage(lines)
    assert result["malformed"] == 0
    assert result["counts"]["INFO"] == 1


def test_unknown_level_and_garbage_are_malformed():
    result = triage(["2026-03-01T08:00:00Z PANIC [reactor-core] ???", "corrupted"])
    assert result["malformed"] == 2


def test_restore_switch_prefers_most_critical_then_alphabetical():
    lines = [
        "t CRITICAL [zeta-pump] a",
        "t CRITICAL [alpha-pump] b",
        "t CRITICAL [zeta-pump] c",
    ]
    assert triage(lines)["restore_switch"] == "zeta-pump"
    tie = ["t CRITICAL [zeta-pump] a", "t CRITICAL [alpha-pump] b"]
    assert triage(tie)["restore_switch"] == "alpha-pump"


def test_no_critical_entries_means_no_restore_switch():
    result = triage(["t INFO [reactor-core] calm"])
    assert result["restore_switch"] is None
    assert result["critical_subsystems"] == []
