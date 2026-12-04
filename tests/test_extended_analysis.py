import pytest

from legacyforge.analysis import analyze, describe, impact, load_graph
from legacyforge.knowledge import Knowledge
from legacyforge.workspace import Workspace


@pytest.mark.parametrize(
    ("dialect", "source", "expected"),
    [
        (
            "ibmi",
            (
                "000100 IDENTIFICATION DIVISION.\n000200 PROGRAM-ID. ENTRY1.\n"
                "000300     COPY REC OF LIB REPLACING ==CALL 'BOGUS'== BY ==X==.\n"
                "000400     EXEC SQL SELECT X FROM LIB/TAB END-EXEC.\n"
                "000500     SELECT SCREEN-F ASSIGN TO WORKSTATION-SCREEN."
            ),
            {
                ("copy-replacing", "LIB/REC", "lib/rec.cpy"),
                ("sql-from", "LIB/TAB", "lib/tab.pf"),
                ("assign-device", "SCREEN", "screen.dspf"),
            },
        ),
        (
            "gnucobol",
            (
                '>>SOURCE FORMAT FREE\nPROGRAM-ID. ENTRY1.\nCOPY "rec.cpy".\n'
                '>>SOURCE FORMAT FIXED\n000100*CALL "BOGUS".\n000200 CALL "ENTRY1".'
            ),
            {("copy", "REC", "lib/rec.cpy"), ("call", "ENTRY1", "entry.cbl")},
        ),
        (
            "enterprise",
            (
                "000100 IDENTIFICATION DIVISION.\n000200 PROGRAM-ID. ENTRY1.\n"
                "000300     COPY REC IN LIB.\n000400     CALL WS-PGM.\n"
                "000500     EXEC SQL SELECT X FROM LIB.TAB END-EXEC."
            ),
            {
                ("copy", "LIB/REC", "lib/rec.cpy"),
                ("call", "WS-PGM", None),
                ("sql-from", "LIB.TAB", "lib/tab.pf"),
            },
        ),
    ],
)
def test_dialect_snapshot(tmp_path, dialect, source, expected):
    files = {
        "entry.cbl": source,
        "lib/rec.cpy": "01 AMOUNT PIC 99.",
        "lib/tab.pf": "A R ROW",
        "screen.dspf": "A R MAIN",
    }
    for path, content in files.items():
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_text(content, encoding="utf-8")
    engine = Knowledge(Workspace(tmp_path, "demo"))
    graph = analyze(engine, list(files), dialect=dialect)
    assert {(e.kind, e.expression, e.target) for e in graph.edges} == expected
    assert load_graph(engine) == graph
    assert describe(graph, "entry.cbl", limit=1)["dialect"] == dialect
    if dialect == "gnucobol":
        assert impact(graph, "ENTRY1")["cycle_members"] == ["entry.cbl"]


def test_cobol_scope_and_operations(tmp_path):
    files = {
        "member.cbl": """IDENTIFICATION DIVISION.
PROGRAM-ID. MEMBER.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
SELECT LEDGER ASSIGN TO LEDGERFILE.
DATA DIVISION.
FILE SECTION.
FD LEDGER.
01 RECORD-DATA PIC X.
LINKAGE SECTION.
01 REQUEST PIC X.
PROCEDURE DIVISION USING REQUEST RETURNING RESULT.
MAIN.
    PERFORM SHOW-ROW THRU FINISH.
    PERFORM 3 TIMES CONTINUE END-PERFORM.
    OPEN INPUT LEDGER.
    READ LEDGER.
    EXEC SQL CALL REBUILD END-EXEC.
    EXEC SQL COMMIT END-EXEC.
    MOVE 8 TO RETURN-CODE.
SHOW-ROW.
    DISPLAY "PERFORM BOGUS".
FINISH.
    GOBACK.
""",
        "rebuild.sql": "CREATE PROCEDURE REBUILD() LANGUAGE SQL BEGIN\nROLLBACK;\nEND",
        "driver.clle": "DCLF FILE(UI/SCREEN)\nCALL PGM(MEMBER)",
        "ui/screen.dspf": "A R SCREEN",
    }
    for path, content in files.items():
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_text(content, encoding="utf-8")
    engine = Knowledge(Workspace(tmp_path, "demo"))
    graph = analyze(engine, list(files), "free")
    assert {(e.kind, e.target) for e in graph.edges} == {
        ("cl-dclf", "ui/screen.dspf"),
        ("cl-call", "member.cbl"),
        ("sql-call", "rebuild.sql"),
    }
    names = {s.id: s.name for s in graph.declarations}
    assert {(e.kind, e.expression, names.get(e.target)) for e in graph.operations} == {
        ("parameter", "REQUEST", "REQUEST"),
        ("returning", "RESULT", None),
        ("perform", "SHOW-ROW", "SHOW-ROW"),
        ("perform-through", "FINISH", "FINISH"),
        ("file-open-input", "LEDGER", "LEDGER"),
        ("file-read", "LEDGER", "LEDGER"),
        ("commit", "COMMIT", None),
        ("return-code", "8", None),
        ("sql-create-procedure", "REBUILD", None),
        ("rollback", "ROLLBACK", None),
        ("layout-parent", "LEDGER", "LEDGER"),
    }
    assert {"RECORD-DATA", "MAIN", "FILE", "LEDGER"}.issubset(names.values())
    full = describe(graph, "member.cbl")
    page = describe(graph, "member.cbl", 2, 3)
    assert page["entries"] == full["entries"][2:5]
    assert impact(graph, "REBUILD")["transitive"] == ["driver.clle"]
