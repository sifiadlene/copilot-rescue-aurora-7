"""Bridge between learner-edited Python station systems and the game.

Each system is a module in the configured systems directory with a fixed
function signature, plus optional declared companion files. The game asks for
a system's status; we reload the learner's files (see ``station/loader.py``),
run them on a fixed synthetic scenario and check the result against the
scenario's independently written expectations. Loading, running and checking
all happen inside the timeout. Any failure is reported as offline instead of
crashing.
"""

from __future__ import annotations

import json
import threading
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from station import loader

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"


@dataclass(frozen=True)
class System:
    name: str
    module: str
    function: str
    scenario: Callable[[], tuple[tuple, dict]]
    check: Callable[[Any], tuple[bool, Any]]
    files: tuple[str, ...] = ()  # declared companion files, e.g. a policy helper
    # When True, ``scenario`` returns a list of (args, kwargs) cases; the
    # function runs once per case and ``check`` receives the list of results.
    multi: bool = False


def same(a: Any, b: Any) -> bool:
    """Deep equality that also compares types, so ``True`` never passes for ``1``."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def _reactor_scenario() -> tuple[tuple, dict]:
    lines = (FIXTURES / "reactor.log").read_text(encoding="utf-8").splitlines()
    return (lines,), {}


def _reactor_check(result: Any) -> tuple[bool, Any]:
    expected = json.loads((FIXTURES / "reactor_expected.json").read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        return False, {"reason": "triage() must return a dict."}
    if not same(result, expected):
        diff = [k for k, v in expected.items() if not same(result.get(k), v)] or sorted(set(result) - set(expected))
        return False, {"reason": "Diagnostics do not match the reactor scenario.", "mismatch": sorted(diff)}
    return True, {"restore_switch": result["restore_switch"]}


def _fixture(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def _fixture_scenario(name: str, *arg_keys: str) -> Callable[[], tuple[tuple, dict]]:
    """Pass the fixture's ``arg_keys`` values, in order, as positional arguments."""

    def scenario() -> tuple[tuple, dict]:
        data = _fixture(name)
        return tuple(data[key] for key in arg_keys), {}

    return scenario


def _fixture_check(name: str, label: str, details: Callable[[dict], Any]) -> Callable[[Any], tuple[bool, Any]]:
    """Compare with the fixture's independently written ``expected`` answer."""

    def check(result: Any) -> tuple[bool, Any]:
        expected = _fixture(name)["expected"]
        if not isinstance(result, dict):
            return False, {"reason": f"{label} must return a dict."}
        if not same(result, expected):
            keys = set(expected) | set(result)
            mismatch = sorted(k for k in keys if k not in expected or k not in result or not same(result[k], expected[k]))
            return False, {"reason": f"{label} does not match the station scenario.", "mismatch": mismatch}
        return True, details(expected)

    return check


def _evacuation_scenario() -> list[tuple[tuple, dict]]:
    return [
        ((case["systems"], case["rescued"], case["required_crew"]), {})
        for case in _fixture("evacuation.json")["scenarios"]
    ]


def _evacuation_check(results: list[Any]) -> tuple[bool, Any]:
    """Every scenario (ready and blocked) must match, so constant answers fail."""
    cases = _fixture("evacuation.json")["scenarios"]
    for case, result in zip(cases, results):
        if not isinstance(result, dict):
            return False, {"reason": "evaluate_evacuation() must return a dict."}
        if not same(result, case["expected"]):
            keys = set(case["expected"]) | set(result)
            mismatch = sorted(
                k for k in keys if k not in case["expected"] or k not in result or not same(result[k], case["expected"][k])
            )
            return False, {
                "reason": f"evaluate_evacuation() does not match the {case['name']} scenario.",
                "mismatch": mismatch,
            }
    blocked = next(c for c in cases if not c["expected"]["ready"])
    return True, {"scenarios": len(cases), "blockers": len(blocked["expected"]["blockers"])}


SYSTEMS: dict[str, System] = {
    "reactor_triage": System(
        name="reactor_triage",
        module="reactor_triage.py",
        function="triage",
        scenario=_reactor_scenario,
        check=_reactor_check,
    ),
    "docking_control": System(
        name="docking_control",
        module="docking_control.py",
        function="assign_docks",
        scenario=_fixture_scenario("docking.json", "ships", "docks"),
        check=_fixture_check(
            "docking.json",
            "assign_docks()",
            lambda e: {"docked": len(e["assignments"]), "waiting": len(e["waiting"])},
        ),
        files=("docking_policy.py",),
    ),
    "thruster_controls": System(
        name="thruster_controls",
        module="thruster_controls.py",
        function="plan_burn",
        scenario=_fixture_scenario("thrusters.json", "target", "thrusters"),
        check=_fixture_check(
            "thrusters.json",
            "plan_burn()",
            lambda e: {"fuel": e["fuel"], "achieved": e["achieved"]},
        ),
    ),
    "navigation_archive": System(
        name="navigation_archive",
        module="navigation_archive.py",
        function="find_route",
        scenario=_fixture_scenario("navigation.json", "edges", "start", "destination"),
        check=_fixture_check(
            "navigation.json",
            "find_route()",
            lambda e: {"route": " -> ".join(e["path"]), "cost": e["cost"]},
        ),
    ),
    "rescue_coordination": System(
        name="rescue_coordination",
        module="rescue_coordination.py",
        function="assign_rescues",
        scenario=_fixture_scenario("rescue.json", "crew", "pods"),
        check=_fixture_check(
            "rescue.json",
            "assign_rescues()",
            lambda e: {"assigned": len(e["assignments"]), "unassigned": len(e["unassigned"])},
        ),
    ),
    "evacuation_console": System(
        name="evacuation_console",
        module="evacuation_console.py",
        function="evaluate_evacuation",
        scenario=_evacuation_scenario,
        check=_evacuation_check,
        multi=True,
    ),
}


def system_status(name: str, systems_dir: str | Path, timeout: float = 2.0) -> dict:
    system = SYSTEMS.get(name)
    if system is None:
        return {"system": name, "online": False, "error": "unknown_system"}

    outcome: dict[str, Any] = {}

    def run() -> None:
        try:
            # The namespace lives until the learner function and check finish.
            with loader.loaded(systems_dir, system.module, system.files) as module:
                func = getattr(module, system.function, None)
                if not callable(func):
                    raise AttributeError(f"{system.module} must define {system.function}()")
                if system.multi:
                    results = [func(*args, **kwargs) for args, kwargs in system.scenario()]
                    outcome["checked"] = system.check(results)
                else:
                    args, kwargs = system.scenario()
                    outcome["checked"] = system.check(func(*args, **kwargs))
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

    online, details = outcome["checked"]
    status = {"system": name, "online": online, "details": details}
    if not online:
        status["error"] = "wrong_result"
    return status
