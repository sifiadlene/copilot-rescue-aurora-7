"""Docking control — Chapter 2 starter (you edit this file and docking_policy.py).

The station game calls ``assign_docks(ships, docks)`` and opens the docking
door only when every ship gets the dock the contract below describes.

Keep the function names and return shape exactly as documented: the game and
the tests depend on them.

Inputs (lists of dicts; extra keys are ignored)::

    ships = [{"id": str, "size": int}, ...]
    docks = [{"id": str, "capacity": int, "online": bool}, ...]

Rules:
- IDs are nonempty, case-sensitive strings. Size and capacity are positive
  integers (``True``/``False`` are not integers here). ``online`` is a bool.
- Invalid containers or fields, and duplicate IDs within ships or within
  docks, raise ``ValueError``. Inputs are never mutated.
- Process ships by ascending ID. Each ship takes the first dock, by ascending
  ID, that ``docking_policy.can_dock`` accepts and that no earlier ship took.
  Each dock accepts one ship. A ship with no such dock waits.

``assign_docks`` returns::

    {
        "assignments": [{"ship": ship_id, "dock": dock_id}, ...],  # processing order
        "waiting": [ship_id, ...],                                  # processing order
    }
"""

from __future__ import annotations

from .docking_policy import can_dock


def assign_docks(ships: list[dict], docks: list[dict]) -> dict:
    # TODO: validate both inputs (see the rules above) before assigning.
    assignments = []
    waiting = []
    for ship in sorted(ships, key=lambda s: s["id"]):
        for dock in sorted(docks, key=lambda d: d["id"]):
            # TODO: a dock that already holds a ship cannot take another one.
            if can_dock(ship, dock):
                assignments.append({"ship": ship["id"], "dock": dock["id"]})
                break
        else:
            waiting.append(ship["id"])
    return {"assignments": assignments, "waiting": waiting}
