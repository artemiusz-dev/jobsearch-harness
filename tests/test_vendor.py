"""The workspace runtime copy: contents, integrity, versions, and that it runs on its own."""
import json
import os
import subprocess
import sys
from pathlib import Path

import privacy_audit
import pytest
import vendor

ROOT = Path(__file__).resolve().parent.parent
VERSION = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def files(dest: Path) -> set[str]:
    return {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}


def fake_plugin(tmp_path: Path, version: str, body: str = "print('hi')\n") -> Path:
    src = tmp_path / f"plugin-{version}-{abs(hash(body))}"
    for rel, text in {".claude-plugin/plugin.json": json.dumps({"version": version}), "scripts/hello.py": body,
                      "config/c.json": "{}", "presets/roles/r.yaml": "a: 1\n", "requirements.txt": "pyyaml\n",
                      "docs/runtime.md": "r\n", "docs/adapters.md": "a\n"}.items():
        (src / rel).parent.mkdir(parents=True, exist_ok=True)
        (src / rel).write_text(text)
    return src


# ---------------------------------------------------------------- contents
def test_bundle_contents(tmp_path):
    dest = tmp_path / ".jobsearch"
    assert vendor.main(["--dest", str(dest)]) == 0
    got = files(dest)
    for f in ["run", "VERSION", "MANIFEST.json", "requirements.txt", "docs/runtime.md", "docs/adapters.md",
              "config/profile.schema.json", "presets/roles/generic.yaml", "presets/markets/poland.md",
              "scripts/tracker_add.py", "scripts/lib/cvbuild.py", "scripts/vendor.py", "scripts/_deps.py"]:
        assert f in got, f
    for dev_only in ["release.py", "privacy_audit.py", "dev_setup.py", "check_commit_msg.py", "init_workspace.py"]:
        assert f"scripts/{dev_only}" not in got
    assert not [f for f in got if f.startswith(("tests/", "template/", "skills/")) or "__pycache__" in f]
    assert len(got) <= 50                                       # one device_commit_files call
    assert (dest / "VERSION").read_text().split()[0] == VERSION
    manifest = json.loads((dest / "MANIFEST.json").read_text())
    assert set(manifest) == got - {"VERSION", "MANIFEST.json"}


def test_bundle_holds_no_personal_data(tmp_path):
    dest = tmp_path / ".jobsearch"
    vendor.main(["--dest", str(dest)])
    problems: list[str] = []
    for rel in sorted(files(dest)):
        privacy_audit.scan_text(rel, (dest / rel).read_text(encoding="utf-8"), None, problems)
    assert not problems, problems


# ---------------------------------------------------------------- integrity
def test_verify_reports_edits_and_missing_files_but_tolerates_extras(tmp_path, capsys):
    dest = tmp_path / ".jobsearch"
    vendor.main(["--dest", str(dest)])
    assert vendor.main(["--verify", "--dest", str(dest)]) == 0
    (dest / "scripts" / "left_over.py").write_text("x")
    assert vendor.main(["--verify", "--dest", str(dest)]) == 0 and "left_over.py" in capsys.readouterr().out
    (dest / "scripts" / "netcalc.py").write_text("edited")
    assert vendor.main(["--verify", "--dest", str(dest)]) == 4 and "netcalc.py" in capsys.readouterr().out
    assert vendor.main(["--verify", "--dest", str(tmp_path / "nothing")]) == 3


def test_check_exit_codes(tmp_path):
    ws = tmp_path / "ws"
    assert vendor.main(["--check", "--workspace", str(ws)]) == 3
    vendor.main(["--dest", str(ws / ".jobsearch")])
    assert vendor.main(["--check", "--workspace", str(ws)]) == 0
    (ws / ".jobsearch" / "run").write_text("edited")
    assert vendor.main(["--check", "--workspace", str(ws)]) == 4


# ---------------------------------------------------------------- versions
def test_upgrades_but_never_downgrades(tmp_path):
    dest = tmp_path / ".jobsearch"
    vendor.write(fake_plugin(tmp_path, "1.2.0"), dest)
    assert vendor.write(fake_plugin(tmp_path, "1.1.0", "print('old')\n"), dest) is False
    assert (dest / "VERSION").read_text().split()[0] == "1.2.0"
    assert vendor.write(fake_plugin(tmp_path, "1.2.0", "print('same version')\n"), dest) is False
    assert vendor.write(fake_plugin(tmp_path, "1.10.0", "print('new')\n"), dest) is True    # numeric, not text, order
    assert (dest / "scripts" / "hello.py").read_text() == "print('new')\n"


def test_never_overwrites_local_edits_silently(tmp_path, capsys):
    dest = tmp_path / ".jobsearch"
    vendor.write(fake_plugin(tmp_path, "1.0.0"), dest)
    (dest / "scripts" / "hello.py").write_text("mine\n")
    newer = fake_plugin(tmp_path, "1.1.0")
    with pytest.raises(vendor.Modified, match="hello.py"):
        vendor.write(newer, dest)
    assert (dest / "scripts" / "hello.py").read_text() == "mine\n"
    assert vendor.write(newer, dest, force=True) is True


def test_upgrade_deletes_nothing(tmp_path, monkeypatch):
    dest = tmp_path / ".jobsearch"
    old = fake_plugin(tmp_path, "1.0.0")
    (old / "scripts" / "gone.py").write_text("x")
    vendor.write(old, dest)

    def refuse(*a, **k):
        raise AssertionError("the data folder may refuse deletion")
    monkeypatch.setattr(os, "remove", refuse)
    monkeypatch.setattr(os, "unlink", refuse)
    assert vendor.write(fake_plugin(tmp_path, "1.1.0"), dest) is True
    assert (dest / "scripts" / "gone.py").exists()
    assert vendor.main(["--verify", "--dest", str(dest)]) == 0


# ---------------------------------------------------------------- the copy runs on its own
def run_copy(ws: Path, *args: str):
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PLUGIN_ROOT", "JOBSEARCH_WORKSPACE")}
    env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{env['PATH']}"     # a python3 that has the packages
    return subprocess.run(["sh", str(ws / ".jobsearch" / "run"), *args], capture_output=True, text=True, env=env, cwd="/")


def test_wrapper_runs_scripts_against_its_own_workspace_and_files(workspace):
    vendor.main(["--dest", str(workspace / ".jobsearch")])
    r = run_copy(workspace, "jobprofile", "--json")
    assert r.returncode == 0, r.stderr
    r = run_copy(workspace, "tracker_query", "match", "Acme")
    assert r.returncode == 0 and "Acme Group" in r.stdout, r.stderr
    r = run_copy(workspace, "vendor", "--verify")
    assert r.returncode == 0, r.stdout + r.stderr
    assert run_copy(workspace).returncode == 64
    # config and presets must come from the copy
    (workspace / ".jobsearch" / "config" / "profile.schema.json").write_text("not json")
    assert run_copy(workspace, "jobprofile").returncode != 0
    assert not list((workspace / ".jobsearch").rglob("__pycache__"))
