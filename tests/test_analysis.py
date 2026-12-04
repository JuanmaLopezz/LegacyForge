import pytest

from legacyforge.analysis import analyze, impact, load_graph
from legacyforge.knowledge import Knowledge
from legacyforge.workspace import InputError, Workspace


def test_graph_evidence_cycles_and_staleness(tmp_path):
    files = {
        "one.cbl": "000100 IDENTIFICATION DIVISION.\n000200 PROGRAM-ID. ONE.\n000300*CALL 'PHANTOM'\n000400     CALL\n000500         'TWO'.\n000600     CALL WS-TARGET.\n000700     COPY REC.",
        "two.cbl": 'IDENTIFICATION DIVISION.\nPROGRAM-ID. TWO.\nDISPLAY "CALL ONE".\nCALL "ONE".',
        "rec.cpy": "       COPY INNER.",
        "inner.cpy": "       01 AMOUNT PIC 99.",
        "driver.clle": "PGM\n/* CALL PGM(BAD) */\nCALL PGM(ONE)\nENDPGM",
    }
    for path, text in files.items():
        (tmp_path / path).write_text(text, encoding="utf-8")
    engine = Knowledge(Workspace(tmp_path, "a"))
    graph = analyze(engine, list(files))
    edges = {(e.source, e.expression, e.target) for e in graph.edges}
    assert edges == {
        ("one.cbl", "TWO", "two.cbl"),
        ("one.cbl", "WS-TARGET", None),
        ("one.cbl", "REC", "rec.cpy"),
        ("two.cbl", "ONE", "one.cbl"),
        ("rec.cpy", "INNER", "inner.cpy"),
        ("driver.clle", "ONE", "one.cbl"),
    }
    multiline = next(e for e in graph.edges if e.expression == "TWO")
    assert (multiline.location.start, multiline.location.end) == (4, 5)
    result = impact(load_graph(engine), "INNER")
    assert impact(graph, "ONE")["cycle_members"] == ["one.cbl", "two.cbl"]
    assert result["direct"] == ["rec.cpy"] and result["transitive"] == [
        "driver.clle",
        "one.cbl",
        "two.cbl",
    ]
    with pytest.raises(InputError):
        analyze(engine, ["bad.rpgle"])
    assert load_graph(engine) == graph


def test_embedded_sql(tmp_path):
    (tmp_path / "a.cbl").write_text(
        "PROGRAM-ID. A.\nEXEC SQL SELECT X INTO :V FROM LIB.TAB END-EXEC.\n*> CALL 'B'\n",
        encoding="utf-8",
    )
    engine = Knowledge(Workspace(tmp_path, "a"))
    graph = analyze(engine, ["a.cbl"], "free")
    assert [(e.kind, e.expression, e.target) for e in graph.edges] == [
        ("sql-from", "LIB.TAB", None)
    ]
