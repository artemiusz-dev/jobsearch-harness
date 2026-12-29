"""The eval suite (evals/, run by `claude plugin eval`) needs a signed-in CLI, so CI checks only that it is well formed."""
import os
import shutil
import subprocess
from pathlib import Path

import jobprofile as jp
import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
CASES = sorted(p.parent for p in (ROOT / "evals").glob("*/case.yaml"))
SKILLS = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}


def frontmatter(path):
    _, head, body = path.read_text(encoding="utf-8").split("---\n", 2)
    return yaml.safe_load(head), body.strip()


@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_case_is_well_formed(case):
    meta = yaml.safe_load((case / "case.yaml").read_text(encoding="utf-8"))
    assert meta["schema_version"] == "1.1" and meta["name"] == case.name
    head, prompt = frontmatter(case / "prompt.md")
    assert head["description"] and prompt
    graders = [frontmatter(g) for g in (case / "graders").glob("*.md")]
    assert any(g["type"] in ("llm", "regex") for g, _ in graders), "nothing checks the answer itself"
    for g, body in graders:
        if g["type"] == "llm":
            assert "PASS if" in body and "FAIL if" in body
        if g.get("tool") == "Skill":
            assert any(s in g["input_match"] for s in SKILLS), g["input_match"]


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
@pytest.mark.parametrize("case", CASES, ids=lambda p: p.name)
def test_fixture_builds_a_valid_workspace(case, tmp_path):
    subprocess.run(["bash", str(case / "fixture.sh")], cwd=tmp_path, check=True, env={"PATH": os.environ["PATH"]})
    assert jp.load_profile(tmp_path)["identity"]["full_name"] == "Alex Example"
