"""Navigation archive — Chapter 4 reference solution.

See ``station/systems/navigation_archive.py`` for the full contract.
"""

from __future__ import annotations

import heapq


def _name(value) -> bool:
    return isinstance(value, str) and value != ""


def _validate(edges, start, destination) -> None:
    if not _name(start) or not _name(destination):
        raise ValueError("start and destination must be nonempty strings")
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    for edge in edges:
        if not isinstance(edge, dict):
            raise ValueError("each edge must be a dict")
        if not _name(edge.get("source")) or not _name(edge.get("target")):
            raise ValueError("edge source and target must be nonempty strings")
        cost = edge.get("cost")
        if not isinstance(cost, int) or isinstance(cost, bool) or cost <= 0:
            raise ValueError("edge cost must be a positive integer")
        if not isinstance(edge.get("open"), bool):
            raise ValueError("edge open must be true or false")


def find_route(edges: list[dict], start: str, destination: str) -> dict:
    _validate(edges, start, destination)

    neighbours: dict[str, list[tuple[str, int]]] = {}
    for edge in edges:
        if edge["open"]:
            neighbours.setdefault(edge["source"], []).append((edge["target"], edge["cost"]))

    # Dijkstra ordered by (cost, path). Costs are positive, so the first time a
    # node is popped its (cost, path) is the smallest, and extending two routes
    # to the same node never changes their lexicographic order.
    queue = [(0, (start,))]
    settled = set()
    while queue:
        cost, path = heapq.heappop(queue)
        node = path[-1]
        if node in settled:
            continue
        if node == destination:
            return {"path": list(path), "cost": cost}
        settled.add(node)
        for target, step in neighbours.get(node, ()):
            if target not in settled:
                heapq.heappush(queue, (cost + step, path + (target,)))
    return {"path": [], "cost": None}
