import json
import shutil
from pathlib import Path

import pytest

from legacyforge.analysis import analyze
from legacyforge.knowledge import Knowledge
from legacyforge.workflows import CASES, ticket_context, ticket_dir, workflow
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


@pytest.mark.parametrize("case", CASES)
def test_review_cases(tmp_path, case):
    root = tmp_path / "demo"
    shutil.copytree(Path(__file__).resolve().parents[1] / "examples/demo", root)
    engine = Knowledge(Workspace(root, "demo"))
    role, _, required = CASES[case]
    symbol = "LEDGER" if "impact" in required else None
    query = "liquidación" if "knowledge" in required else None
    if symbol:
        analyze(engine, [p.relative_to(root).as_posix() for p in (root / "src").iterdir()])
    if query:
        engine.ingest("guide.md")
    if case == "incident":
        engine.upload("joblog.txt", b"Liquidacion: SQLSTATE=23505. Synthetic job.")
    ticket = workflow(engine, "LF-E3", symbol, query, case)
    assert ticket["status"] == "proposed" and ticket["human_approval"] == "pending"
    assert ticket["inputs"] == {
        key: value for key, value in (("symbol", symbol), ("query", query)) if value is not None
    }
    assert {step["agent"] for step in ticket["steps"] if step["status"] == "pending"} == {
        "estandares",
        "qa",
        "seguridad",
    }
    assert any(step["agent"] == role for step in ticket["steps"])
    folder = ticket_dir(engine, "LF-E3")
    assert all((folder / name).is_file() for name in ticket["artifacts"])
    assert ("impact.json" in ticket["artifacts"]) == bool(symbol)
    assert bool(ticket["references"]) == bool(query)
    assert ticket_context(engine, "LF-E3") == ticket
    if case == "incident":
        brief = json.loads((folder / "brief.json").read_text(encoding="utf-8"))
        assert [row["code"] for row in brief["observed_sqlstates"]] == ["23505"]


def test_review_missing_and_stale_evidence(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "demo"))
    with engine.connect(write=True):
        pass
    result = workflow(engine, "LF-EMPTY", None, "ausente", "functional")
    assert result["status"] == "blocked" and not result["references"]
    with pytest.raises(InputError, match="requires an indexed symbol"):
        workflow(engine, "LF-SQL", None, None, "sql")
    path = tmp_path / "target.cbl"
    path.write_text("PROGRAM-ID. TARGET.", encoding="utf-8")
    analyze(engine, [path.name])
    path.write_text("PROGRAM-ID. CHANGED.", encoding="utf-8")
    with pytest.raises(InputError, match="refresh the analysis"):
        workflow(engine, "LF-SQL", "TARGET", None, "sql")
    assert not ticket_dir(engine, "LF-SQL").exists()
