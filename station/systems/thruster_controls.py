"""Thruster controls — Chapter 3 starter (you edit this file).

The station game calls ``plan_burn(target, thrusters)`` and opens the thruster
door only when the burn plan matches the contract below.

Keep the function name and return shape exactly as documented: the game and
the tests depend on them. Ask Copilot for a plan before you change anything.

Inputs (extra record keys are ignored)::

    target: int from -40 through 40
    thrusters: list of at most 4 dicts
        {"id": str, "delta": int, "fuel": int, "max_pulses": int}

Rules:
- IDs are nonempty, case-sensitive, unique strings.
- ``delta`` is nonzero, from -10 through 10. ``fuel`` is positive.
  ``max_pulses`` is 0 through 6. ``True``/``False`` are not integers here.
- Invalid types or bounds, and duplicate IDs, raise ``ValueError``.
  Inputs are never mutated.
- Choose a pulse count (0..max_pulses) for every thruster so the sum of
  ``count * delta`` equals ``target`` and the total ``count * fuel`` is as
  small as possible.
- Ties on fuel: pick the lexicographically smallest tuple of counts, with
  thrusters in ascending ID order.
- Search at most every combination of counts (7**4 = 2401 at most); no
  external optimizer.

``plan_burn`` returns::

    {
        "pulses": [{"thruster": id, "count": int}, ...],  # counts > 0 only, ascending ID
        "fuel": int | None,      # None when the target is unreachable
        "achieved": int | None,  # the target, or None when unreachable
    }

Target 0 returns ``{"pulses": [], "fuel": 0, "achieved": 0}``.
"""

from __future__ import annotations


def plan_burn(target: int, thrusters: list[dict]) -> dict:
    # TODO: validate the inputs (see the rules above).
    # TODO: this only tries one thruster at a time. Combine thrusters, keep the
    # cheapest plan, and break fuel ties as documented.
    for thruster in thrusters:
        for count in range(1, thruster["max_pulses"] + 1):
            if count * thruster["delta"] == target:
                return {
                    "pulses": [{"thruster": thruster["id"], "count": count}],
                    "fuel": count * thruster["fuel"],
                    "achieved": target,
                }
    return {"pulses": [], "fuel": 0, "achieved": 0}
