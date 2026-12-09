"""Docking policy — Chapter 2 starter companion (you edit this file).

``docking_control.assign_docks`` asks this helper whether one ship may use one
dock. The controller owns occupancy; this file only answers the policy
question.

``can_dock(ship, dock)`` returns ``True`` when the dock is online and its
capacity is at least the ship's size (an exact fit is allowed)::

    ship = {"id": str, "size": int}
    dock = {"id": str, "capacity": int, "online": bool}
"""

from __future__ import annotations


def can_dock(ship: dict, dock: dict) -> bool:
    # TODO: an offline dock must never accept a ship.
    return dock["capacity"] > ship["size"]
