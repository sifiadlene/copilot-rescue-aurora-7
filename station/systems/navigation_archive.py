"""Navigation archive — Chapter 4 starter (you edit this file).

The station game calls ``find_route(edges, start, destination)`` and opens the
navigation door only when the route matches the contract below.

Keep the function name and return shape exactly as documented: the game and
the tests depend on them. The archive in ``fixtures/navigation.json`` explains
why some corridors are sealed; read it before you change anything.

Inputs (extra record keys are ignored)::

    edges: list of dicts, each a one-way corridor
        {"source": str, "target": str, "cost": int, "open": bool}
    start: str
    destination: str

Rules:

* Corridors are directed: an edge from A to B does not lead back from B to A.
* Ignore closed corridors (``open`` is false), even when they are cheaper.
* Several corridors may join the same two rooms; each is a separate choice.
* Return the route with the lowest total cost. When several routes cost the
  same, return the one whose list of room IDs is lexicographically smallest
  (plain Python list comparison, so IDs are case-sensitive).
* Cycles are allowed in the map and must not stop the search from finishing.
* ``start == destination``: return ``[start]`` with cost 0.
* No open route: return an empty path with cost ``None``.

Validation: raise ``ValueError`` when ``edges`` is not a list, an edge is not
a dict, ``source``/``target``/``start``/``destination`` is not a nonempty
string, ``cost`` is not a positive integer (``True`` is not an integer here),
or ``open`` is not a bool. IDs are used as given: no trimming or case changes.
Never modify the inputs.

Returns::

    {"path": [str, ...], "cost": int | None}
"""

from collections import deque


def find_route(edges, start, destination):
    # Breadth-first search: finds the route with the fewest corridors.
    neighbours = {}
    for edge in edges:
        neighbours.setdefault(edge["source"], []).append(edge["target"])

    queue = deque([[start]])
    seen = {start}
    while queue:
        path = queue.popleft()
        if path[-1] == destination:
            cost = len(path) - 1
            return {"path": path, "cost": cost}
        for target in neighbours.get(path[-1], []):
            if target not in seen:
                seen.add(target)
                queue.append(path + [target])
    return {"path": [], "cost": None}
