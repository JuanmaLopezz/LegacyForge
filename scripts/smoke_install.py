"""Run using the freshly installed wheel's interpreter, outside the source tree."""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def smoke():
    exe = Path(sys.executable).parent / ("legacyforge.exe" if os.name == "nt" else "legacyforge")
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp)

        def run(*args):
            data = subprocess.check_output([str(exe), *args], cwd=base, timeout=30)
            return json.loads(data)["data"]

        assert run("doctor")["fts5"]
        run("kit", "demo-kit")
        root = base / "demo-kit"
        prefix = ["--root", str(root)]
        assert len(list((root / ".claude/agents").glob("*.md"))) == 11
        run(*prefix, "index", "examples/demo/guide.md")
        hit = run(*prefix, "search", "liquidación")[0]
        paths = [
            "examples/demo/src/" + p
            for p in ("POSTBATCH.cbl", "UPDATEBAL.cbl", "LEDGER.cpy", "RUNPOST.clle")
        ]
        assert run(*prefix, "analyze", *paths)["edges"] == 4
        report = run(*prefix, "impact", "LEDGER")
        assert report["transitive"] == [paths[3]]
        ticket = run(*prefix, "workflow", "LF-001", "LEDGER", "liquidación")
        assert ticket["status"] == "proposed"

        async def verify():
            params = StdioServerParameters(command=str(exe), args=[*prefix, "mcp"], cwd=str(base))
            async with stdio_client(params) as (r, w), ClientSession(r, w) as session:
                await session.initialize()
                found = await session.call_tool("search_knowledge", {"query": "liquidación"})
                assert json.loads(found.content[0].text)["data"][0] == hit
                checked = await session.call_tool("get_ticket_context", {"ticket": "LF-001"})
                assert json.loads(checked.content[0].text)["data"] == ticket

        asyncio.run(verify())
        print("PASS installed CLI, kit, FTS5, verified citation, graph, workflow and MCP session")


if __name__ == "__main__":
    smoke()
