import json
import os
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from app import bridge
from station import loader

ROOT = Path(__file__).resolve().parent.parent


def test_progress_defaults_and_persists_language(client):
    assert client.get("/api/progress").get_json()["language"] == "en"
    response = client.put("/api/progress", json={"language": "fr-CA", "checkpoint": {"x": 64, "y": 320}})
    assert response.status_code == 200
    data = client.get("/api/progress").get_json()
    assert data["language"] == "fr-CA"
    assert data["checkpoint"] == {"x": 64.0, "y": 320.0}


def test_progress_rejects_invalid_and_unknown_fields(client):
    for body in ({"language": "de"}, {"checkpoint": {"x": "a", "y": 1}}, {"rescued": [1]}, {"command": "rm"}, ["x"]):
        response = client.put("/api/progress", json=body)
        assert response.status_code == 400, body
    assert client.get("/api/progress").get_json()["language"] == "en"


def test_progress_reset(client):
    client.put("/api/progress", json={"rescued": ["crew-ines"]})
    assert client.delete("/api/progress").get_json()["rescued"] == []


def test_learner_reactor_is_online_and_names_switch(make_client):
    data = make_client(ROOT / "station" / "systems").get("/api/systems/reactor_triage/status").get_json()
    assert data == {
        "system": "reactor_triage",
        "online": True,
        "details": {"restore_switch": "coolant-pump-b"},
    }


def test_reference_reactor_is_online_and_names_switch(make_client):
    data = make_client(ROOT / "solutions").get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is True
    assert data["details"]["restore_switch"] == "coolant-pump-b"


MANIFEST = json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))
REGISTERED = [m for m in MANIFEST["missions"] if m.get("system")]


@pytest.mark.parametrize("mission", REGISTERED, ids=lambda m: m["system"])
def test_registered_system_has_expected_learner_and_reference_status(make_client, mission):
    system = bridge.SYSTEMS[mission["system"]]
    assert [system.module, *system.files] == mission["files"]
    url = f"/api/systems/{mission['system']}/status"
    starter = make_client(ROOT / "station" / "systems").get(url).get_json()
    assert starter["online"] is (system.name == "reactor_triage"), starter
    if not starter["online"]:
        assert starter["error"], starter
    reference = make_client(ROOT / "solutions").get(url).get_json()
    assert reference["online"] is True, reference


def test_broken_learner_module_reports_offline(make_client, tmp_path):
    systems = tmp_path / "systems"
    systems.mkdir()
    (systems / "reactor_triage.py").write_text("def triage(lines):\n    raise RuntimeError('boom')\n")
    data = make_client(systems).get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is False
    assert "RuntimeError: boom" in data["error"]

    (systems / "reactor_triage.py").write_text("def triage(:\n")
    assert make_client(systems).get("/api/systems/reactor_triage/status").get_json()["online"] is False


def test_slow_learner_module_times_out(make_client, tmp_path):
    systems = tmp_path / "systems"
    systems.mkdir()
    (systems / "reactor_triage.py").write_text("import time\ndef triage(lines):\n    time.sleep(5)\n")
    client = make_client(systems)
    client.application.config["SYSTEM_TIMEOUT_SECONDS"] = 0.2
    data = client.get("/api/systems/reactor_triage/status").get_json()
    assert data == {"system": "reactor_triage", "online": False, "error": "timeout"}


def test_edits_are_picked_up_without_restart(make_client, tmp_path):
    systems = tmp_path / "systems"
    systems.mkdir()
    module = systems / "reactor_triage.py"
    module.write_text("def triage(lines):\n    return {}\n", encoding="utf-8")
    client = make_client(systems)
    response = client.get("/api/systems/reactor_triage/status").get_json()
    assert response["online"] is False
    assert response["error"] == "wrong_result"
    module.write_text((ROOT / "solutions" / "reactor_triage.py").read_text(encoding="utf-8"), encoding="utf-8")
    assert client.get("/api/systems/reactor_triage/status").get_json()["online"] is True


@pytest.mark.parametrize(
    "report",
    [
        {"ready": True, "blockers": []},
        {"ready": False, "blockers": ["crew:Crew-02", "crew:crew-03", "system:docking_control", "system:rescue_coordination"]},
    ],
    ids=["always-ready", "always-blocked"],
)
def test_constant_evacuation_report_stays_offline(tmp_path, report):
    systems = tmp_path / "systems"
    systems.mkdir()
    (systems / "evacuation_console.py").write_text(f"def evaluate_evacuation(s, r, q):\n    return {report!r}\n")
    status = bridge.system_status("evacuation_console", systems)
    assert status["online"] is False and status["error"] == "wrong_result"


def test_unknown_system_is_rejected(client):
    assert client.get("/api/systems/..%2Fsecrets/status").status_code == 404
    assert client.get("/api/systems/os/status").status_code == 404


def test_index_and_missions(client):
    assert b"<canvas" in client.get("/").data
    assert client.get("/api/missions").get_json()["missions"][1]["system"] == "reactor_triage"


MISSION_TEXT_FIELDS = ("title", "story", "objective", "expected", "check", "solution")
MISSION_LIST_FIELDS = ("features", "files", "prompts", "hints")


def _map_ids(source: str, table: str) -> set[str]:
    import re

    block = re.search(rf"export const {table} = \{{(.*?)\}};", source, re.S)
    assert block, f"{table} missing from level.js"
    return set(re.findall(r':\s*"([^"]+)"', block.group(1)))


def test_manifest_matches_assets_bridge_locales_and_map():
    manifest = json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))
    missions = manifest["missions"]
    assert [m["id"] for m in missions] == list(range(len(missions)))
    assert len({m["slug"] for m in missions}) == len(missions)

    systems = [m["system"] for m in missions if m["system"]]
    assert set(bridge.SYSTEMS) == set(systems)
    for mission in missions:
        if not mission["system"]:
            continue
        system = bridge.SYSTEMS[mission["system"]]
        assert mission["files"] == [system.module, *system.files]
        for name in mission["files"]:
            assert loader.check_basename(name) == name
        assert list((ROOT / mission["test"]).rglob("test_*.py")), mission["test"]

    for lang in ("en", "fr-CA"):
        strings = json.loads((ROOT / "app" / "static" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))
        for mission in missions:
            prefix = f"mission.{mission['id']}."
            for field in MISSION_TEXT_FIELDS:
                assert isinstance(strings.get(prefix + field), str) and strings[prefix + field], (lang, prefix + field)
            for field in MISSION_LIST_FIELDS:
                assert isinstance(strings.get(prefix + field), list) and strings[prefix + field], (lang, prefix + field)
            for name in mission.get("files") or []:
                assert f"station/systems/{name}" in strings[prefix + "files"], (lang, name)
        for key in ("mission.done.title", "mission.done.story"):
            assert strings.get(key), (lang, key)
        for system in systems:
            assert strings.get(f"ui.terminal.{system}"), (lang, system)

    level = (ROOT / "app" / "static" / "js" / "engine" / "level.js").read_text(encoding="utf-8")
    assert _map_ids(level, "DOOR_IDS") == {door for m in missions for door in m["doors"]}
    assert _map_ids(level, "CREW_IDS") == {m["crew"] for m in missions if m["crew"]}
    assert _map_ids(level, "TERMINAL_SYSTEMS") == set(systems)


REACTOR_WITH_HELPER = (
    "import json\n"
    "from .reactor_helper import expected\n"
    "def triage(lines):\n"
    "    return expected()\n"
)


def helper_returning(switch: str) -> str:
    expected = json.loads((ROOT / "fixtures" / "reactor_expected.json").read_text(encoding="utf-8"))
    expected["restore_switch"] = switch
    return f"def expected():\n    return {expected!r}\n"


@pytest.fixture
def helper_system(monkeypatch):
    """Pretend the reactor declares a companion helper, like the docking chapter."""
    system = replace(bridge.SYSTEMS["reactor_triage"], files=("reactor_helper.py",))
    monkeypatch.setitem(bridge.SYSTEMS, "reactor_triage", system)


def leaked_from(folder: Path) -> list[str]:
    return [name for name, m in list(sys.modules.items()) if str(folder) in str(getattr(m, "__file__", None) or "")]


def write_pair(folder: Path, switch: str) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "reactor_triage.py").write_text(REACTOR_WITH_HELPER, encoding="utf-8")
    helper = folder / "reactor_helper.py"
    helper.write_text(helper_returning(switch), encoding="utf-8")
    return helper


def test_rapid_same_size_helper_edit_in_same_tick_is_picked_up(helper_system, make_client, tmp_path):
    helper = write_pair(tmp_path / "systems", "coolant-pump-a")
    stamp = helper.stat().st_mtime_ns
    client = make_client(tmp_path / "systems")
    assert client.get("/api/systems/reactor_triage/status").get_json()["online"] is False

    edited = helper_returning("coolant-pump-b")
    assert len(edited) == len(helper_returning("coolant-pump-a"))
    helper.write_text(edited, encoding="utf-8")
    os.utime(helper, ns=(stamp, stamp))
    data = client.get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is True and data["details"]["restore_switch"] == "coolant-pump-b"


def test_alternating_systems_directories_never_mix_helpers(helper_system, tmp_path):
    write_pair(tmp_path / "a", "coolant-pump-b")
    write_pair(tmp_path / "b", "plasma-valve")
    path_before = list(sys.path)
    for folder, online in [("a", True), ("b", False), ("a", True), ("b", False)]:
        assert bridge.system_status("reactor_triage", tmp_path / folder)["online"] is online
    assert sys.path == path_before
    assert not leaked_from(tmp_path)


def test_loader_namespace_is_removed_after_success_and_error(tmp_path):
    (tmp_path / "main.py").write_text("from .helper import value\n", encoding="utf-8")
    (tmp_path / "helper.py").write_text("def value():\n    return 7\n", encoding="utf-8")
    with loader.loaded(tmp_path, "main.py", ["helper.py"]) as module:
        assert module.value() == 7
        namespace = module.__package__
        assert f"{namespace}.helper" in sys.modules
    assert not [name for name in sys.modules if name.startswith(namespace)]

    with pytest.raises(RuntimeError):
        with loader.loaded(tmp_path, "main.py", ["helper.py"]) as module:
            namespace = module.__package__
            raise RuntimeError("check failed")
    assert not [name for name in sys.modules if name.startswith(namespace)]


def test_loader_rejects_undeclared_unsafe_and_missing_files(tmp_path):
    (tmp_path / "main.py").write_text("from .secret import x\n", encoding="utf-8")
    (tmp_path / "secret.py").write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(ImportError):
        loader.load(tmp_path, "main.py")
    for bad in ("../main.py", "sub/main.py", "main.txt", ""):
        with pytest.raises(ValueError):
            loader.load(tmp_path, "main.py", [bad])
    with pytest.raises(FileNotFoundError):
        loader.load(tmp_path, "main.py", ["absent.py"])
    assert not leaked_from(tmp_path)


@pytest.mark.parametrize("order", [["a.py", "b.py"], ["b.py", "a.py"]])
def test_companions_may_import_each_other_in_any_declared_order(tmp_path, order):
    (tmp_path / "main.py").write_text("from .a import f\n", encoding="utf-8")
    (tmp_path / "a.py").write_text("from .b import g\n\ndef f():\n    return g() + 1\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("def g():\n    return 1\n", encoding="utf-8")
    with loader.loaded(tmp_path, "main.py", order) as module:
        assert module.f() == 2
    assert not leaked_from(tmp_path)


@pytest.mark.parametrize(
    "body",
    [
        "return []",
        "return None",
        "e = expected(); e['counts']['CRITICAL'] = 5.0; return e",
        "e = expected(); e['malformed'] = True; return e",
        "e = expected(); e['extra'] = 1; return e",
    ],
)
def test_malformed_and_bool_for_int_results_are_offline(make_client, tmp_path, body):
    systems = tmp_path / "systems"
    systems.mkdir()
    expected = (ROOT / "fixtures" / "reactor_expected.json").read_text(encoding="utf-8")
    source = f"import json\ndef expected():\n    return json.loads({expected!r})\ndef triage(lines):\n    {body}\n"
    (systems / "reactor_triage.py").write_text(source, encoding="utf-8")
    data = make_client(systems).get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is False
    assert data["error"] == "wrong_result"


def test_helper_failures_propagate_as_explicit_offline_errors(helper_system, make_client, tmp_path):
    systems = tmp_path / "systems"
    helper = write_pair(systems, "coolant-pump-b")
    client = make_client(systems)

    helper.write_text("def expected():\n    raise KeyError('dock')\n", encoding="utf-8")
    assert "KeyError" in client.get("/api/systems/reactor_triage/status").get_json()["error"]

    helper.write_text("def expected(:\n", encoding="utf-8")
    assert "SyntaxError" in client.get("/api/systems/reactor_triage/status").get_json()["error"]

    helper.unlink()
    assert "FileNotFoundError" in client.get("/api/systems/reactor_triage/status").get_json()["error"]

    write_pair(systems, "coolant-pump-b")
    (systems / "reactor_triage.py").write_text("def other():\n    pass\n", encoding="utf-8")
    assert "AttributeError" in client.get("/api/systems/reactor_triage/status").get_json()["error"]
