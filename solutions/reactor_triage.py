"""Reactor diagnostics — Chapter 1 reference solution.

See ``station/systems/reactor_triage.py`` for the full contract.
"""

from __future__ import annotations

import re

LEVELS = ("INFO", "WARN", "ERROR", "CRITICAL")
LINE_PATTERN = re.compile(r"^(\S+)\s+(\w+)\s+\[([^\]]+)\]\s*(.*)$")


def parse_line(line: str) -> tuple[str, str] | None:
    """Return (LEVEL, subsystem) for a valid line, otherwise None."""
    match = LINE_PATTERN.match(line.strip())
    if not match:
        return None
    level = match.group(2).upper()
    if level not in LEVELS:
        return None
    return level, match.group(3).strip()


def triage(lines: list[str]) -> dict:
    counts = {level: 0 for level in LEVELS}
    critical_by_subsystem: dict[str, int] = {}
    malformed = 0

    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parsed = parse_line(line)
        if parsed is None:
            malformed += 1
            continue
        level, subsystem = parsed
        counts[level] += 1
        if level == "CRITICAL":
            critical_by_subsystem[subsystem] = critical_by_subsystem.get(subsystem, 0) + 1

    restore_switch = None
    if critical_by_subsystem:
        restore_switch = min(critical_by_subsystem, key=lambda name: (-critical_by_subsystem[name], name))

    return {
        "counts": counts,
        "critical_subsystems": sorted(critical_by_subsystem),
        "restore_switch": restore_switch,
        "malformed": malformed,
    }
