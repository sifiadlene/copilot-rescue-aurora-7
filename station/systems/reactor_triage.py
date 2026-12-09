"""Reactor diagnostics — Chapter 1 starter (you edit this file).

The station game calls ``triage(lines)`` with the reactor log and uses
``restore_switch`` to decide which reactor switch powers the sealed door.

Keep the function names and return shape exactly as documented: the game and
the tests depend on them. Ask Copilot to explain this file before you change it.

Log line format::

    <timestamp> <LEVEL> [<subsystem>] <message>

Rules:
- LEVEL is one of INFO, WARN, ERROR, CRITICAL and may appear in any letter case.
- Lines may have leading or trailing spaces.
- Blank lines and lines starting with ``#`` are ignored (not malformed).
- Any other line that does not match the format is counted as malformed.

``triage`` returns::

    {
        "counts": {"INFO": int, "WARN": int, "ERROR": int, "CRITICAL": int},
        "critical_subsystems": [sorted unique subsystem names with CRITICAL entries],
        "restore_switch": subsystem with the most CRITICAL entries
                          (ties: alphabetically first; None if no CRITICAL),
        "malformed": int,
    }
"""

from __future__ import annotations

import re

LEVELS = ("INFO", "WARN", "ERROR", "CRITICAL")
LINE_PATTERN = re.compile(r"^(\S+)\s+(\w+)\s+\[([^\]]+)\]\s*(.*)$")


def parse_line(line: str) -> tuple[str, str] | None:
    """Return (LEVEL, subsystem) for a valid line, otherwise None."""
    match = LINE_PATTERN.match(line)
    if not match:
        return None
    level = match.group(2)
    if level not in LEVELS:
        return None
    return level, match.group(3)


def triage(lines: list[str]) -> dict:
    counts = {level: 0 for level in LEVELS}
    critical_by_subsystem: dict[str, int] = {}
    malformed = 0

    for line in lines:
        if line.startswith("#"):
            continue
        parsed = parse_line(line)
        if parsed is None:
            malformed += 1
            continue
        level, subsystem = parsed
        counts[level] += 1
        if level == "CRITICAL":
            critical_by_subsystem[subsystem] = critical_by_subsystem.get(subsystem, 0) + 1

    # TODO: pick the subsystem with the most CRITICAL entries
    # (ties: alphabetically first; None when there are none).
    restore_switch = None

    return {
        "counts": counts,
        "critical_subsystems": sorted(critical_by_subsystem),
        "restore_switch": restore_switch,
        "malformed": malformed,
    }
