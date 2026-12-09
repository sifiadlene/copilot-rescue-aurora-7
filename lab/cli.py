"""Facilitator CLI.

    python -m lab skip-to 2     apply reference solutions for chapters before 2
    python -m lab status        show which station systems are online
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_manifest() -> dict:
    return json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))


def skip_to(chapter: int, root: Path = ROOT) -> list[str]:
    """Copy reference solutions for every core mission before ``chapter``.

    Existing learner files are backed up to ``.lab-backups/<timestamp>/`` first.
    Returns the list of applied system names.
    """
    manifest = json.loads((root / "missions" / "manifest.json").read_text(encoding="utf-8"))
    targets = [m for m in manifest["missions"] if m.get("system") and m["id"] < chapter]
    backup_dir = root / ".lab-backups" / datetime.now().strftime("%Y%m%d-%H%M%S")
    applied = []
    for mission in targets:
        for name in mission.get("files") or [f"{mission['system']}.py"]:
            source = root / "solutions" / name
            dest = root / "station" / "systems" / name
            if dest.exists():
                backup_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dest, backup_dir / name)
            shutil.copy2(source, dest)
        applied.append(mission["system"])
    return applied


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
    skip.add_argument("chapter", type=int)
    sub.add_parser("status", help="show station system status")
    args = parser.parse_args(argv)

    if args.command == "skip-to":
        applied = skip_to(args.chapter)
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
