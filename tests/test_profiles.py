import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_claude_profiles_match_catalog():
    adapters = dict(runpy.run_path(str(ROOT / "scripts/sync_agents.py"))["adapters"]())
    actual = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / ".claude/agents").glob("*.md")}
    assert actual == adapters
    assert len(actual) == 18
    assert {
        "ingeniero-conocimiento",
        "analista-impacto",
        "ingeniero-modernizacion",
        "investigador-incidentes",
        "ingeniero-rendimiento",
        "analista-funcional",
        "programador-interactivo",
    } <= actual.keys()


def test_platform_templates():
    templates = ROOT / "templates"
    compile_cl = (templates / "cl/cl_compile_template.clp").read_text(encoding="utf-8").upper()
    assert "DLTPGM" not in compile_cl and compile_cl.count("REPLACE(*NO)") == 2
    for name in ("batch_template.cbl", "interactive_template.cbl"):
        lines = (templates / "cobol" / name).read_text(encoding="utf-8").splitlines()
        assert all(len(line) <= 72 for line in lines if line[6:7] != "*")
    sql = (templates / "sql/stored_proc_template.sql").read_text(encoding="utf-8")
    assert sql.count("EXIT HANDLER") == 2 and "WITH UR" not in sql
