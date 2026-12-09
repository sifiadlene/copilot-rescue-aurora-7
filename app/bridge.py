"""Bridge between learner-edited Python station systems and the game.

Each system is a module in the configured systems directory with a fixed
function signature. The game asks for a system's status; we reload the
learner's module, run it on a fixed synthetic scenario and report whether the
system is online. Any failure is reported as offline instead of crashing.
"""

from __future__ import annotations

import importlib.util
import json
import threading
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"


@dataclass(frozen=True)
class System:
    name: str
    module: str
    function: str
    scenario: Callable[[], tuple[tuple, dict]]
    check: Callable[[Any], tuple[bool, Any]]


def _reactor_scenario() -> tuple[tuple, dict]:
    lines = (FIXTURES / "reactor.log").read_text(encoding="utf-8").splitlines()
    return (lines,), {}


def _reactor_check(result: Any) -> tuple[bool, Any]:
    expected = json.loads((FIXTURES / "reactor_expected.json").read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        return False, {"reason": "triage() must return a dict."}
    if result != expected:
        diff = {k: {"got": result.get(k), "expected_type": type(v).__name__} for k, v in expected.items() if result.get(k) != v}
        return False, {"reason": "Diagnostics do not match the reactor scenario.", "mismatch": sorted(diff)}
    return True, {"restore_switch": result["restore_switch"]}


SYSTEMS: dict[str, System] = {
    "reactor_triage": System(
        name="reactor_triage",
        module="reactor_triage.py",
        function="triage",
        scenario=_reactor_scenario,
        check=_reactor_check,
    ),
}


def _load_function(systems_dir: Path, system: System) -> Callable:
    path = systems_dir / system.module
    if not path.is_file():
        raise FileNotFoundError(f"{system.module} not found in {systems_dir}")
    spec = importlib.util.spec_from_file_location(f"lab_system_{system.name}", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    func = getattr(module, system.function, None)
    if not callable(func):
        raise AttributeError(f"{system.module} must define {system.function}()")
    return func


def system_status(name: str, systems_dir: str | Path, timeout: float = 2.0) -> dict:
    system = SYSTEMS.get(name)
    if system is None:
        return {"system": name, "online": False, "error": "unknown_system"}

    outcome: dict[str, Any] = {}

    def run() -> None:
        try:
            func = _load_function(Path(systems_dir), system)
            args, kwargs = system.scenario()
            outcome["result"] = func(*args, **kwargs)
        except BaseException as exc:  # learner code may raise anything
            outcome["error"] = f"{type(exc).__name__}: {exc}"
            outcome["trace"] = traceback.format_exc(limit=3)

    worker = threading.Thread(target=run, daemon=True)
    worker.start()
    worker.join(timeout)

    if worker.is_alive():
        return {"system": name, "online": False, "error": "timeout"}
    if "error" in outcome:
        return {"system": name, "online": False, "error": outcome["error"]}

    online, details = system.check(outcome.get("result"))
    status = {"system": name, "online": online, "details": details}
    if not online:
        status["error"] = "wrong_result"
    return status
