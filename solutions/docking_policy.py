"""Docking policy — Chapter 2 reference companion."""

from __future__ import annotations


def can_dock(ship: dict, dock: dict) -> bool:
    """A dock accepts a ship when it is online and big enough (exact fit allowed)."""
    return dock["online"] is True and dock["capacity"] >= ship["size"]
