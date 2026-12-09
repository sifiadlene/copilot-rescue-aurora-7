"""Thruster controls — Chapter 3 reference solution.

See ``station/systems/thruster_controls.py`` for the full contract.
"""

from __future__ import annotations

from itertools import product

MAX_THRUSTERS = 4
MAX_PULSES = 6


def _int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _validate(target, thrusters) -> None:
    if not _int(target) or not -40 <= target <= 40:
        raise ValueError("target must be an integer from -40 through 40")
    if not isinstance(thrusters, list) or len(thrusters) > MAX_THRUSTERS:
        raise ValueError(f"thrusters must be a list of at most {MAX_THRUSTERS}")
    seen = set()
    for thruster in thrusters:
        if not isinstance(thruster, dict):
            raise ValueError("each thruster must be a dict")
        ident = thruster.get("id")
        if not isinstance(ident, str) or not ident:
            raise ValueError("thruster id must be a nonempty string")
        if ident in seen:
            raise ValueError(f"duplicate thruster id: {ident}")
        seen.add(ident)
        delta, fuel, max_pulses = (thruster.get(k) for k in ("delta", "fuel", "max_pulses"))
        if not _int(delta) or delta == 0 or not -10 <= delta <= 10:
            raise ValueError(f"thruster {ident} has an invalid delta")
        if not _int(fuel) or fuel <= 0:
            raise ValueError(f"thruster {ident} has an invalid fuel")
        if not _int(max_pulses) or not 0 <= max_pulses <= MAX_PULSES:
            raise ValueError(f"thruster {ident} has an invalid max_pulses")


def plan_burn(target: int, thrusters: list[dict]) -> dict:
    _validate(target, thrusters)
    ordered = sorted(thrusters, key=lambda t: t["id"])

    best = None  # (fuel, counts)
    # product() yields count tuples in lexicographic order, so keeping only a
    # strictly cheaper plan leaves the smallest tuple among equal-fuel plans.
    for counts in product(*(range(t["max_pulses"] + 1) for t in ordered)):
        if sum(c * t["delta"] for c, t in zip(counts, ordered)) != target:
            continue
        fuel = sum(c * t["fuel"] for c, t in zip(counts, ordered))
        if best is None or fuel < best[0]:
            best = (fuel, counts)

    if best is None:
        return {"pulses": [], "fuel": None, "achieved": None}
    fuel, counts = best
    pulses = [{"thruster": t["id"], "count": c} for c, t in zip(counts, ordered) if c > 0]
    return {"pulses": pulses, "fuel": fuel, "achieved": target}
