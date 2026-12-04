import asyncio
import json
import subprocess
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from legacyforge.cli import main


def test_plugin_mcp_requires_explicit_absolute_root(monkeypatch, capsys):
    monkeypatch.setenv("LEGACYFORGE_PROJECT_ROOT", "relative")
    assert main(["mcp", "--plugin-project"]) == 2
    assert "authorized absolute directory" in capsys.readouterr().err


def cli(root, *args):
    return json.loads(
        subprocess.check_output(
            [sys.executable, "-m", "legacyforge.cli", "--root", str(root), *args]
        )
    )["data"]


def test_cli_to_stdio(tmp_path):
    (tmp_path / "manual.md").write_text("El lote registra transferencias.", encoding="utf-8")
    assert cli(tmp_path, "init")["documents"] == 0
    doc = cli(tmp_path, "index", "manual.md")[0]
    assert cli(tmp_path, "delete", doc["document_id"])["preview"] == doc
    hit = cli(tmp_path, "search", "transferencias")[0]
    assert doc["document_id"] == hit["reference"]["document"]["document_id"]
    (tmp_path / "batch.cbl").write_text("PROGRAM-ID. BATCH.\nCOPY LEDGER.", encoding="utf-8")
    (tmp_path / "LEDGER.cpy").write_text("01 AMOUNT PIC 99.", encoding="utf-8")
    cli(tmp_path, "analyze", "batch.cbl", "LEDGER.cpy")
    ticket = cli(tmp_path, "workflow", "T1", "LEDGER", "transferencias")

    async def verify():
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "legacyforge.cli", "--root", str(tmp_path), "mcp"]
        )
        async with (
            stdio_client(params) as (reader, writer),
            ClientSession(reader, writer) as session,
        ):
            await session.initialize()
            tools = {t.name for t in (await session.list_tools()).tools}
            assert {
                "search_knowledge",
                "get_document",
                "get_document_excerpt",
                "list_documents",
                "get_project_context",
            } <= tools
            assert not ({"index_workspace", "delete", "exec"} & tools)
            found = await session.call_tool("search_knowledge", {"query": "transferencias"})
            assert json.loads(found.content[0].text)["data"][0] == hit
            ins = await session.call_tool(
                "get_document_excerpt",
                {"document_id": doc["document_id"], "chunk_id": hit["reference"]["chunk_id"]},
            )
            assert json.loads(ins.content[0].text)["data"]["text"] == hit["text"]
            invalid = await session.call_tool("search_knowledge", {"query": "x", "limit": 999})
            assert json.loads(invalid.content[0].text)["status"] == "error"
            impact = await session.call_tool("analyze_impact", {"symbol": "LEDGER"})
            assert json.loads(impact.content[0].text)["data"]["direct"] == ["batch.cbl"]
            result = await session.call_tool("get_ticket_context", {"ticket": "T1"})
            assert json.loads(result.content[0].text)["data"] == ticket

    asyncio.run(verify())
