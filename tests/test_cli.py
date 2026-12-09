import json
import shutil
from pathlib import Path

import pytest

from lab.cli import SkipError, main, skip_to
from station.loader import check_basename

ROOT = Path(__file__).resolve().parent.parent


def make_workspace(tmp_path: Path, every_solution: bool = False) -> Path:
    for folder in ("missions", "solutions", "station/systems"):
        (tmp_path / folder).mkdir(parents=True)
    shutil.copy2(ROOT / "missions" / "manifest.json", tmp_path / "missions" / "manifest.json")
    for source in (ROOT / "solutions").glob("*.py") if every_solution else [ROOT / "solutions" / "reactor_triage.py"]:
        shutil.copy2(source, tmp_path / "solutions" / source.name)
    (tmp_path / "station" / "systems" / "reactor_triage.py").write_text("# my work\n")
    return tmp_path


def learner_files(root: Path) -> dict[str, str]:
    return {p.name: p.read_text(encoding="utf-8") for p in (root / "station" / "systems").glob("*.py")}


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


@pytest.mark.parametrize("chapter", [-1, 8, True])
def test_skip_to_rejects_chapters_outside_0_to_7(tmp_path, chapter):
    root = make_workspace(tmp_path, every_solution=True)
    with pytest.raises(SkipError):
        skip_to(chapter, root)
    assert learner_files(root) == {"reactor_triage.py": "# my work\n"}


def test_skip_to_0_applies_nothing_and_7_applies_every_reference(tmp_path):
    root = make_workspace(tmp_path, every_solution=True)
    assert skip_to(0, root) == []
    assert skip_to(7, root) == [
        "reactor_triage",
        "docking_control",
        "thruster_controls",
        "navigation_archive",
        "rescue_coordination",
        "evacuation_console",
    ]
    for name, text in learner_files(root).items():
        assert text == (root / "solutions" / name).read_text(encoding="utf-8")
    assert "docking_policy.py" in learner_files(root)


def test_skip_to_stops_before_copying_when_a_source_is_missing(tmp_path):
    root = make_workspace(tmp_path, every_solution=True)
    (root / "solutions" / "docking_policy.py").unlink()
    with pytest.raises(SkipError, match="docking_policy.py"):
        skip_to(3, root)
    assert learner_files(root) == {"reactor_triage.py": "# my work\n"}
    assert not (root / ".lab-backups").exists()


def test_skip_to_rejects_unsafe_declared_file_names(tmp_path):
    root = make_workspace(tmp_path, every_solution=True)
    manifest = json.loads((root / "missions" / "manifest.json").read_text(encoding="utf-8"))
    manifest["missions"][2]["files"].append("../escape.py")
    (root / "missions" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(SkipError, match="escape"):
        skip_to(3, root)
    assert learner_files(root) == {"reactor_triage.py": "# my work\n"}


def test_skip_to_backs_up_the_docking_helper_and_keeps_earlier_backups(tmp_path):
    root = make_workspace(tmp_path, every_solution=True)
    systems = root / "station" / "systems"
    (systems / "docking_control.py").write_text("# docks v1\n")
    (systems / "docking_policy.py").write_text("# helper v1\n")
    skip_to(3, root)
    (systems / "docking_policy.py").write_text("# helper v2\n")
    skip_to(3, root)
    skip_to(3, root)

    runs = sorted(p for p in (root / ".lab-backups").iterdir() if p.is_dir())
    assert len(runs) == 3
    helpers = sorted(p.read_text() for p in (root / ".lab-backups").rglob("docking_policy.py"))
    assert "# helper v1\n" in helpers and "# helper v2\n" in helpers
    assert [p.read_text() for p in (root / ".lab-backups").rglob("reactor_triage.py")].count("# my work\n") == 1


def test_skip_to_never_touches_saved_progress(tmp_path):
    root = make_workspace(tmp_path, every_solution=True)
    skip_to(7, root)
    created = {p.relative_to(root).parts[0] for p in root.rglob("*") if p.is_file()}
    assert created <= {"missions", "solutions", "station", ".lab-backups"}


def test_cli_reports_invalid_chapter_without_traceback(capsys):
    assert main(["skip-to", "9"]) == 2
    assert "between 0 and 7" in capsys.readouterr().err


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
    assert lines[0] == "ONLINE  reactor_triage restore_switch=coolant-pump-b"
    assert lines[1].startswith("OFFLINE docking_control assign_docks() does not match")
    assert all(line.startswith("OFFLINE ") for line in lines[1:])

    monkeypatch.setenv("LAB_SYSTEMS_DIR", str(ROOT / "solutions"))
    main(["status"])
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "ONLINE  reactor_triage restore_switch=coolant-pump-b"
    assert lines[1] == "ONLINE  docking_control docked=3, waiting=1"
    assert lines[2] == "ONLINE  thruster_controls fuel=15, achieved=21"
    assert lines[3] == "ONLINE  navigation_archive route=hangar -> galley -> bridge, cost=6"
    assert lines[4] == "ONLINE  rescue_coordination assigned=3, unassigned=2"
    assert lines[5] == "ONLINE  evacuation_console scenarios=2, blockers=4"
