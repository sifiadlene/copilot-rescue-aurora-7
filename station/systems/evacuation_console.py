"""Evacuation console — Chapter 6 starter (you edit this file).

The station game calls ``evaluate_evacuation(systems, rescued, required_crew)``
and opens the evacuation door only when the readiness report matches the
contract below, both for a station that is ready and for one that is not.

Keep the function name and return shape exactly as documented: the game and
the tests depend on them.

Inputs::

    systems:       dict mapping system ID -> bool (True means ONLINE)
    rescued:       list of crew IDs already rescued
    required_crew: list of crew IDs that must be rescued before evacuation

The five station system IDs are ``reactor_triage``, ``docking_control``,
``thruster_controls``, ``navigation_archive`` and ``rescue_coordination``.

Rules:

* ``systems`` may hold any subset of the five IDs. Every system that is
  missing or ``False`` is a blocker ``"system:<id>"``.
* Every required crew ID that is not in ``rescued`` is a blocker
  ``"crew:<id>"``. Extra rescued crew are harmless.
* ``blockers`` lists every blocker, sorted in lexicographic order
  (plain ``sorted()``).
* ``ready`` is ``True`` exactly when ``blockers`` is empty.
* Crew IDs are compared exactly as given (case-sensitive, no trimming).

Validation: raise ``ValueError`` when ``systems`` is not a dict, holds an
unknown system key or a non-bool value, when ``rescued`` or
``required_crew`` is not a list, or when a crew ID is not a nonempty string
or appears twice in the same list. Never modify the inputs.

Returns::

    {"ready": bool, "blockers": [str, ...]}
"""


def evaluate_evacuation(systems, rescued, required_crew):
    # TODO: missing systems, crew blockers, sorting and validation.
    blockers = []
    for name, online in systems.items():
        if online is False:
            blockers.append("system:" + name)
    return {"ready": not blockers, "blockers": blockers}
