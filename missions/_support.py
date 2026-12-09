"""Load a station system from the configured systems directory.

By default tests target your work in ``station/systems``. Set
``LAB_SYSTEMS_DIR=solutions`` to run the same tests against the reference
solutions (this is what CI does).
"""

from __future__ import annotations

import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def systems_dir() -> Path:
    configured = os.environ.get("LAB_SYSTEMS_DIR", "station/systems")
    path = Path(configured)
    return path if path.is_absolute() else ROOT / path


def load_system(name: str):
    path = systems_dir() / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"lab_test_{name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module
