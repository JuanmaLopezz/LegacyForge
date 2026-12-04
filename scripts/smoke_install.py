"""Run using the freshly installed wheel's interpreter, outside the source tree."""

import argparse
import asyncio
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def verify_web(exe, root, hit):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    env = {k: v for k, v in os.environ.items() if not k.startswith("LEGACYFORGE_")}
    reader = secrets.token_urlsafe(40)
    env.update(LEGACYFORGE_API_TOKEN=secrets.token_urlsafe(40), LEGACYFORGE_READ_TOKEN=reader)
    proc = subprocess.Popen([exe, "--root", root, "serve", "--port", str(port)], cwd=root, env=env)
    try:
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and proc.poll() is None:
            try:
                with urlopen(url + "/health", timeout=1) as response:
                    assert json.load(response) == {"status": "ok"}
                break
            except URLError:
                time.sleep(0.1)
        else:
            raise RuntimeError("installed web server did not start")
        for path, marker in (("/", b"Biblioteca local"), ("/assets/app.js", b"/api/v1/")):
            with urlopen(url + path, timeout=3) as response:
                assert marker in response.read()
        search = Request(
            url + "/api/v1/search",
            data=json.dumps({"query": "liquidación"}).encode(),
            headers={"Authorization": "Bearer " + reader, "Content-Type": "application/json"},
        )
        with urlopen(search, timeout=3) as response:
            assert json.load(response)[0] == hit
        print("PASS installed serve command, bundled UI and citation shared with CLI and MCP")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def smoke(web=False):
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
        assert len(list((root / ".claude/agents").glob("*.md"))) == 18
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
        graph = run(*prefix, "graph", paths[0], "--limit", "25")
        assert any(row["kind"] == "division" for row in graph["entries"])
        review = run(
            *prefix,
            "review",
            "LF-002",
            "--case",
            "modernization",
            "--symbol",
            "LEDGER",
            "--query",
            "liquidación",
        )
        assert review["human_approval"] == "pending"

        async def verify():
            params = StdioServerParameters(command=str(exe), args=[*prefix, "mcp"], cwd=str(base))
            async with stdio_client(params) as (r, w), ClientSession(r, w) as session:
                await session.initialize()
                found = await session.call_tool("search_knowledge", {"query": "liquidación"})
                assert json.loads(found.content[0].text)["data"][0] == hit
                checked = await session.call_tool("get_ticket_context", {"ticket": "LF-001"})
                assert json.loads(checked.content[0].text)["data"] == ticket
                member = await session.call_tool("inspect_source_graph", {"path": paths[0]})
                assert json.loads(member.content[0].text)["data"] == graph

        asyncio.run(verify())
        print("PASS installed CLI, kit, FTS5, verified citation, graph, workflow and MCP session")
        if web:
            verify_web(exe, root, hit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web", action="store_true", help="also exercise the installed web extra")
    smoke(parser.parse_args().web)
