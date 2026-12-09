from pathlib import Path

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


def test_starter_reactor_is_offline_without_crashing(make_client):
    data = make_client(ROOT / "station" / "systems").get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is False
    assert data["error"] == "wrong_result"


def test_reference_reactor_is_online_and_names_switch(make_client):
    data = make_client(ROOT / "solutions").get("/api/systems/reactor_triage/status").get_json()
    assert data["online"] is True
    assert data["details"]["restore_switch"] == "coolant-pump-b"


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
    module.write_text("def triage(lines):\n    return {}\n")
    client = make_client(systems)
    assert client.get("/api/systems/reactor_triage/status").get_json()["online"] is False
    module.write_text((ROOT / "solutions" / "reactor_triage.py").read_text(encoding="utf-8"), encoding="utf-8")
    assert client.get("/api/systems/reactor_triage/status").get_json()["online"] is True


def test_unknown_system_is_rejected(client):
    assert client.get("/api/systems/..%2Fsecrets/status").status_code == 404
    assert client.get("/api/systems/os/status").status_code == 404


def test_index_and_missions(client):
    assert b"<canvas" in client.get("/").data
    assert client.get("/api/missions").get_json()["missions"][1]["system"] == "reactor_triage"
