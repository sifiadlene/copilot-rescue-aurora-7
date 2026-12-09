"""Rescue coordination — Chapter 5 starter (you edit this file).

The station game calls ``assign_rescues(crew, pods)`` and opens the rescue door
only when the assignment matches the contract below.

Keep the function name and return shape exactly as documented: the game and
the tests depend on them. The issue template
``.github/ISSUE_TEMPLATE/rescue-coordination.md`` holds the brief you hand to
Copilot.

Inputs (extra record keys are ignored)::

    crew: list of dicts  {"id": str, "priority": int}
    pods: list of dicts  {"id": str, "seats": int, "online": bool}

Rules:

* Process crew by descending ``priority``, then ascending ``id``.
* Each crew member takes the first pod, by ascending ``id``, that is online
  and still has a free seat. Each assignment uses one seat.
* Offline pods and pods with 0 seats never receive crew; no pod is overfilled.
* Crew left without a seat are listed in ``unassigned``. That is a normal
  result, not an error.
* ``assignments`` and ``unassigned`` both follow the processing order.
* IDs are compared exactly as given (case-sensitive, no trimming).

Validation: raise ``ValueError`` when ``crew`` or ``pods`` is not a list, a
record is not a dict, an ``id`` is not a nonempty string, crew or pod IDs are
duplicated, ``priority``/``seats`` is not an integer >= 0 (``True`` is not an
integer here), or ``online`` is not a bool. Never modify the inputs.

Returns::

    {"assignments": [{"crew": str, "pod": str}, ...], "unassigned": [str, ...]}
"""


def assign_rescues(crew, pods):
    assignments = []
    unassigned = []
    for member in crew:
        for pod in pods:
            if pod["online"]:
                assignments.append({"crew": member["id"], "pod": pod["id"]})
                break
        else:
            unassigned.append(member["id"])
    return {"assignments": assignments, "unassigned": unassigned}
