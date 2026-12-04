import shutil
from pathlib import Path

import pytest

from legacyforge.analysis import analyze
from legacyforge.knowledge import Knowledge
from legacyforge.workflows import ticket_context, ticket_dir, workflow
from legacyforge.workspace import InputError, Workspace


def test_ticket_provenance_and_stale_sources(tmp_path):
    root = tmp_path / "demo"
    shutil.copytree(Path(__file__).resolve().parents[1] / "examples/demo", root)
    engine = Knowledge(Workspace(root, "demo"))
    paths = [p.relative_to(root).as_posix() for p in (root / "src").iterdir()]
    analyze(engine, paths)
    engine.ingest("guide.md")
    manifest = workflow(engine, "LF-1", "LEDGER", "liquidación")
    assert manifest == ticket_context(engine, "LF-1")
    assert manifest["references"][0]["document"]["path"] == "guide.md"
    assert manifest["human_approval"] == "pending"
    assert (ticket_dir(engine, "LF-1") / "design.md").is_file()
    with pytest.raises(InputError):
        workflow(engine, "LF-1", "LEDGER", "liquidación")
    with pytest.raises(InputError):
        ticket_context(Knowledge(Workspace(root, "other")), "LF-1")
    empty = workflow(engine, "LF-2", "LEDGER", "xyzzy")
    assert empty["status"] == "blocked" and not empty["references"]
    (root / "guide.md").write_text("contenido actualizado", encoding="utf-8")
    with pytest.raises(InputError):
        workflow(engine, "LF-3", "LEDGER", "liquidación")
    assert not ticket_dir(engine, "LF-3").exists()
