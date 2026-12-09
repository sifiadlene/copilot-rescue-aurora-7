"""Rescue coordination — Chapter 5 reference solution.

See ``station/systems/rescue_coordination.py`` for the full contract.
"""

from __future__ import annotations


def _count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _records(items, kind: str, fields: dict) -> None:
    if not isinstance(items, list):
        raise ValueError(f"{kind} must be a list")
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError(f"each {kind} record must be a dict")
        ident = item.get("id")
        if not isinstance(ident, str) or not ident:
            raise ValueError(f"{kind} id must be a nonempty string")
        if ident in seen:
            raise ValueError(f"duplicate {kind} id: {ident}")
        seen.add(ident)
        for field, valid in fields.items():
            if not valid(item.get(field)):
                raise ValueError(f"{kind} {ident} has an invalid {field}")


def assign_rescues(crew: list[dict], pods: list[dict]) -> dict:
    _records(crew, "crew", {"priority": _count})
    _records(pods, "pod", {"seats": _count, "online": lambda v: isinstance(v, bool)})

    # Remaining seats per usable pod, in ascending ID order. Our own dict, so
    # the caller's pod records are never changed.
    free = {p["id"]: p["seats"] for p in sorted(pods, key=lambda p: p["id"]) if p["online"] and p["seats"] > 0}

    assignments, unassigned = [], []
    for member in sorted(crew, key=lambda c: (-c["priority"], c["id"])):
        pod = next((pid for pid, seats in free.items() if seats > 0), None)
        if pod is None:
            unassigned.append(member["id"])
            continue
        free[pod] -= 1
        assignments.append({"crew": member["id"], "pod": pod})
    return {"assignments": assignments, "unassigned": unassigned}
