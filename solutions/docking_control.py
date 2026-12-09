"""Docking control — Chapter 2 reference solution.

See ``station/systems/docking_control.py`` for the full contract.
"""

from __future__ import annotations

from .docking_policy import can_dock


def _positive_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _validate(records, label: str, fields: dict) -> None:
    if not isinstance(records, list):
        raise ValueError(f"{label} must be a list")
    seen = set()
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"each {label[:-1]} must be a dict")
        ident = record.get("id")
        if not isinstance(ident, str) or not ident:
            raise ValueError(f"{label[:-1]} id must be a nonempty string")
        if ident in seen:
            raise ValueError(f"duplicate {label[:-1]} id: {ident}")
        seen.add(ident)
        for field, valid in fields.items():
            if field not in record or not valid(record[field]):
                raise ValueError(f"{label[:-1]} {ident} has an invalid {field}")


def assign_docks(ships: list[dict], docks: list[dict]) -> dict:
    _validate(ships, "ships", {"size": _positive_int})
    _validate(docks, "docks", {"capacity": _positive_int, "online": lambda v: isinstance(v, bool)})

    occupied: set[str] = set()
    assignments = []
    waiting = []
    ordered_docks = sorted(docks, key=lambda d: d["id"])
    for ship in sorted(ships, key=lambda s: s["id"]):
        for dock in ordered_docks:
            if dock["id"] not in occupied and can_dock(ship, dock):
                occupied.add(dock["id"])
                assignments.append({"ship": ship["id"], "dock": dock["id"]})
                break
        else:
            waiting.append(ship["id"])
    return {"assignments": assignments, "waiting": waiting}
