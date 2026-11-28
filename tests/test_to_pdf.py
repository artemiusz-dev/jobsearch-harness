"""PDF conversion must work next to data on a folder that refuses deletion: convert elsewhere, copy the PDF over."""
from pathlib import Path

import pytest
from lib import cvbuild as cb


def fake_soffice(seen, content=b"new build"):
    class Result:
        returncode, stdout, stderr = 0, "", ""

    def run(cmd, **kwargs):
        outdir, source = Path(cmd[cmd.index("--outdir") + 1]), Path(cmd[-1])
        seen.update(outdir=outdir, source=source, source_exists=source.is_file())
        (outdir / f"{source.stem}.pdf").write_bytes(content)
        return Result()
    return run


def make(tmp_path):
    folder = tmp_path / "acme"
    folder.mkdir()
    (folder / "x.docx").write_bytes(b"docx")
    return folder


def test_converts_outside_the_target_folder_and_leaves_only_the_pdf(tmp_path, monkeypatch):
    folder, seen = make(tmp_path), {}
    monkeypatch.setattr(cb.subprocess, "run", fake_soffice(seen))
    pdf = cb.to_pdf(str(folder / "x.docx"), str(folder))
    assert pdf == str(folder / "x.pdf") and Path(pdf).read_bytes() == b"new build"
    assert seen["outdir"] != folder and seen["source"].parent != folder and seen["source_exists"]
    assert sorted(p.name for p in folder.iterdir()) == ["x.docx", "x.pdf"]
    assert not seen["outdir"].exists()                          # the temporary folder is cleaned up


def test_rebuild_works_when_the_old_pdf_cannot_be_removed(tmp_path, monkeypatch):
    folder, seen = make(tmp_path), {}
    (folder / "x.pdf").write_bytes(b"old build")

    def refuse(path, *a, **k):
        raise PermissionError(1, "Operation not permitted", str(path))
    monkeypatch.setattr(cb.os, "remove", refuse)
    monkeypatch.setattr(cb.subprocess, "run", fake_soffice(seen))
    cb.to_pdf(str(folder / "x.docx"), str(folder))
    assert (folder / "x.pdf").read_bytes() == b"new build"


def test_failed_conversion_is_an_error_even_if_an_old_pdf_stays(tmp_path, monkeypatch):
    folder = make(tmp_path)
    (folder / "x.pdf").write_bytes(b"old build")

    def refuse(path, *a, **k):
        raise PermissionError(1, "Operation not permitted", str(path))

    class Result:
        returncode, stdout, stderr = 0, "", ""                  # soffice can exit 0 without writing anything
    monkeypatch.setattr(cb.os, "remove", refuse)
    monkeypatch.setattr(cb.subprocess, "run", lambda *a, **k: Result())
    with pytest.raises(RuntimeError, match="PDF conversion failed"):
        cb.to_pdf(str(folder / "x.docx"), str(folder))
