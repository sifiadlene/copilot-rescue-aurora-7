"""Facilitator CLI.

    python -m lab skip-to 2     apply reference solutions for chapters before 2
    python -m lab skip-to 7     apply every reference solution (all six systems)
    python -m lab status        show which station systems are online

skip-to only copies files. It never touches saved game progress: no rescues
are recorded and the player is not moved.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRST_CHAPTER = 0
LAST_CHAPTER = 7  # one past the final mission: apply every reference


class SkipError(ValueError):
    """Raised before any file is touched when skip-to cannot run safely."""


def load_manifest() -> dict:
    return json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))


def skip_to(chapter: int, root: Path = ROOT) -> list[str]:
    """Copy reference solutions for every core mission before ``chapter``.

    Every declared source is checked first; if anything is missing or unsafe,
    nothing is copied. Existing learner files are backed up to a new, unique
    ``.lab-backups/<timestamp>-<random>/`` directory, so repeated calls keep
    earlier backups. Returns the list of applied system names.
    """
    if isinstance(chapter, bool) or not isinstance(chapter, int) or not FIRST_CHAPTER <= chapter <= LAST_CHAPTER:
        raise SkipError(f"Chapter must be between {FIRST_CHAPTER} and {LAST_CHAPTER}, got {chapter!r}.")
    from station.loader import check_basename

    manifest = json.loads((root / "missions" / "manifest.json").read_text(encoding="utf-8"))
    targets = [m for m in manifest["missions"] if m.get("system") and m["id"] < chapter]

    plan: list[tuple[Path, Path]] = []
    problems: list[str] = []
    for mission in targets:
        for name in mission.get("files") or [f"{mission['system']}.py"]:
            try:
                check_basename(name)
            except ValueError as exc:
                problems.append(str(exc))
                continue
            source = root / "solutions" / name
            if not source.is_file():
                problems.append(f"Missing reference file: solutions/{name}")
            plan.append((source, root / "station" / "systems" / name))
    if problems:
        raise SkipError("Nothing was copied. " + " ".join(problems))

    existing = [dest for _, dest in plan if dest.exists()]
    if existing:
        backups = root / ".lab-backups"
        backups.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_dir = Path(tempfile.mkdtemp(prefix=f"{stamp}-", dir=backups))
        for dest in existing:
            shutil.copy2(dest, backup_dir / dest.name)
    for source, dest in plan:
        shutil.copy2(source, dest)
    return [m["system"] for m in targets]


def systems_dir() -> Path:
    return Path(os.environ.get("LAB_SYSTEMS_DIR", ROOT / "station" / "systems"))


def status() -> list[dict]:
    from app.bridge import system_status

    results = []
    for mission in load_manifest()["missions"]:
        if mission.get("system"):
            results.append(system_status(mission["system"], systems_dir()))
    return results


def describe(result: dict) -> str:
    state = "ONLINE " if result["online"] else "OFFLINE"
    details = result.get("details") or {}
    if result["online"]:
        extra = ", ".join(f"{k}={v}" for k, v in details.items())
    else:
        extra = details.get("reason") or result.get("error", "")
        if details.get("mismatch"):
            extra += f" (check: {', '.join(details['mismatch'])})"
    return f"{state} {result['system']} {extra}".rstrip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m lab")
    sub = parser.add_subparsers(dest="command", required=True)
    skip = sub.add_parser("skip-to", help="apply reference solutions for earlier chapters")
    skip.add_argument("chapter", type=int, help=f"{FIRST_CHAPTER}-{LAST_CHAPTER}; 7 applies every reference")
    sub.add_parser("status", help="show station system status")
    args = parser.parse_args(argv)

    if args.command == "skip-to":
        try:
            applied = skip_to(args.chapter)
        except SkipError as exc:
            print(f"skip-to: {exc}", file=sys.stderr)
            return 2
        if applied:
            print(f"Applied reference solutions: {', '.join(applied)} (backups in .lab-backups/)")
        else:
            print("Nothing to apply.")
        return 0

    for result in status():
        print(describe(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
