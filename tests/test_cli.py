import json
import shutil
from pathlib import Path

from lab.cli import main, skip_to
from station.loader import check_basename

ROOT = Path(__file__).resolve().parent.parent


def make_workspace(tmp_path: Path) -> Path:
    for folder in ("missions", "solutions", "station/systems"):
        (tmp_path / folder).mkdir(parents=True)
    shutil.copy2(ROOT / "missions" / "manifest.json", tmp_path / "missions" / "manifest.json")
    shutil.copy2(ROOT / "solutions" / "reactor_triage.py", tmp_path / "solutions" / "reactor_triage.py")
    (tmp_path / "station" / "systems" / "reactor_triage.py").write_text("# my work\n")
    return tmp_path


def test_skip_to_applies_earlier_solutions_and_backs_up(tmp_path):
    root = make_workspace(tmp_path)
    assert skip_to(2, root) == ["reactor_triage"]
    learner = root / "station" / "systems" / "reactor_triage.py"
    assert learner.read_text() == (root / "solutions" / "reactor_triage.py").read_text()
    backups = list((root / ".lab-backups").rglob("reactor_triage.py"))
    assert len(backups) == 1 and backups[0].read_text() == "# my work\n"


def test_skip_to_current_chapter_changes_nothing(tmp_path):
    root = make_workspace(tmp_path)
    assert skip_to(1, root) == []
    assert (root / "station" / "systems" / "reactor_triage.py").read_text() == "# my work\n"
    assert not (root / ".lab-backups").exists()


def test_manifest_systems_have_starter_and_solution():
    manifest = json.loads((ROOT / "missions" / "manifest.json").read_text(encoding="utf-8"))
    for mission in manifest["missions"]:
        assert mission.get("completion", "rescue") in ("rescue", "evacuation")
        assert mission["slug"] not in manifest.get("comingNext", [])
        if mission["system"]:
            files = mission.get("files") or [f"{mission['system']}.py"]
            assert f"{mission['system']}.py" in files
            for name in files:
                assert check_basename(name) == name
                assert (ROOT / "station" / "systems" / name).is_file()
                assert (ROOT / "solutions" / name).is_file()
            assert (ROOT / mission["test"]).is_dir()


def test_status_reports_offline_reason_and_online_switch(monkeypatch, capsys):
    monkeypatch.setenv("LAB_SYSTEMS_DIR", str(ROOT / "station" / "systems"))
    main(["status"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("OFFLINE reactor_triage Diagnostics do not match")
    assert all(line.startswith("OFFLINE ") for line in lines)

    monkeypatch.setenv("LAB_SYSTEMS_DIR", str(ROOT / "solutions"))
    main(["status"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "ONLINE  reactor_triage restore_switch=coolant-pump-b"
    assert lines[1] == "ONLINE  docking_control docked=3, waiting=1"
    assert lines[2] == "ONLINE  thruster_controls fuel=15, achieved=21"
    assert lines[3] == "ONLINE  navigation_archive route=hangar -> galley -> bridge, cost=6"
    assert lines[4] == "ONLINE  rescue_coordination assigned=3, unassigned=2"
    assert lines[5] == "ONLINE  evacuation_console scenarios=2, blockers=4"
