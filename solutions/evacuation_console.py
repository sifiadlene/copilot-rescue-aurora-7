"""Evacuation console — reference solution for Chapter 6.

See ``station/systems/evacuation_console.py`` for the contract.
"""

SYSTEM_IDS = (
    "reactor_triage",
    "docking_control",
    "thruster_controls",
    "navigation_archive",
    "rescue_coordination",
)


def _crew_ids(name, value):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list")
    seen = set()
    for ident in value:
        if not isinstance(ident, str) or not ident:
            raise ValueError(f"{name} IDs must be nonempty strings")
        if ident in seen:
            raise ValueError(f"duplicate {name} ID: {ident!r}")
        seen.add(ident)
    return seen


def evaluate_evacuation(systems, rescued, required_crew):
    if not isinstance(systems, dict):
        raise ValueError("systems must be a dict")
    for key, online in systems.items():
        if key not in SYSTEM_IDS:
            raise ValueError(f"unknown system: {key!r}")
        if not isinstance(online, bool):
            raise ValueError(f"system {key!r} must be True or False")
    rescued_ids = _crew_ids("rescued", rescued)
    _crew_ids("required_crew", required_crew)

    blockers = [f"system:{key}" for key in SYSTEM_IDS if not systems.get(key, False)]
    blockers += [f"crew:{ident}" for ident in required_crew if ident not in rescued_ids]
    blockers.sort()
    return {"ready": not blockers, "blockers": blockers}
