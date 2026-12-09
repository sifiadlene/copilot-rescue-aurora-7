"""Load a station system from the configured systems directory.

By default tests target your work in ``station/systems``. Set
``LAB_SYSTEMS_DIR=solutions`` to run the same tests against the reference
solutions (this is what CI does).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from station.loader import load

ROOT = Path(__file__).resolve().parent.parent


def systems_dir() -> Path:
    configured = os.environ.get("LAB_SYSTEMS_DIR", "station/systems")
    path = Path(configured)
    return path if path.is_absolute() else ROOT / path


def declared_files(name: str) -> list[str]:
    """Files the manifest declares for ``name`` (default: just ``<name>.py``)."""
    manifest = json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))
    for mission in manifest["missions"]:
        if mission.get("system") == name:
            return list(mission.get("files") or [f"{name}.py"])
    return [f"{name}.py"]


def load_system(name: str):
    """Load ``<name>.py`` and its declared companions from the systems directory."""
    return load(systems_dir(), f"{name}.py", declared_files(name))
