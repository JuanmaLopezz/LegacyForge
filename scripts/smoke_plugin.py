"""Verify the ZIP with Claude Code, with inferencing confined to a closed local endpoint."""

import argparse
import json
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile


def smoke(bundle, claude):
    with tempfile.TemporaryDirectory(prefix="lf-plugin-", ignore_cleanup_errors=True) as directory:
        root = Path(directory)
        plugin = root / "plugin"
        project = root / "project fixture"
        project.mkdir()
        with ZipFile(bundle) as archive:
            assert {"LICENSE", "NOTICE"} <= set(archive.namelist())
            archive.extractall(plugin)
        env = {
            key: value
            for key, value in os.environ.items()
            if not key.upper().startswith(("ANTHROPIC_", "CLAUDE_CODE_"))
            and not key.upper().endswith("_PROXY")
        }
        env.update(
            PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"],
            LEGACYFORGE_PROJECT_ROOT=str(project),
            LEGACYFORGE_PROJECT_ID="release-fixture",
            CLAUDE_CONFIG_DIR=str(root / "config"),
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            DISABLE_TELEMETRY="1",
            DISABLE_AUTOUPDATER="1",
            ANTHROPIC_API_KEY="synthetic-plugin-check",
            API_TIMEOUT_MS="1000",
            CLAUDE_CODE_MAX_RETRIES="0",
        )
        subprocess.run(
            [claude, "plugin", "validate", str(plugin)],
            cwd=project,
            env=env,
            check=True,
            timeout=30,
        )
        (project / "fixture.md").write_text("Synthetic IBM i release fixture.", encoding="utf-8")
        subprocess.run(
            [
                sys.executable,
                "-Im",
                "legacyforge.cli",
                "--project",
                "release-fixture",
                "index",
                "fixture.md",
            ],
            cwd=project,
            env=env,
            check=True,
            stdout=subprocess.DEVNULL,
            timeout=20,
        )
        message = {
            "type": "user",
            "session_id": "",
            "parent_tool_use_id": None,
            "message": {"role": "user", "content": [{"type": "text", "text": "Local validation."}]},
        }
        with socket.socket() as blocked:
            blocked.bind(("127.0.0.1", 0))
            env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{blocked.getsockname()[1]}"
            run = subprocess.run(
                [
                    claude,
                    "--debug-file",
                    str(root / "client.log"),
                    "--print",
                    "--verbose",
                    "--input-format",
                    "stream-json",
                    "--output-format",
                    "stream-json",
                    "--setting-sources",
                    "project",
                    "--max-turns",
                    "1",
                    "--plugin-dir",
                    str(plugin),
                ],
                input=json.dumps(message) + "\n",
                cwd=root,
                env=env,
                encoding="utf-8",
                capture_output=True,
                timeout=30,
                check=False,  # The intentionally unreachable provider can fail after init.
            )
        events = (json.loads(line) for line in run.stdout.splitlines() if line.startswith("{"))
        init = next(
            (e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {}
        )
        if not any(item.get("status") == "connected" for item in init.get("mcp_servers", [])):
            log = root / "client.log"
            if log.is_file():
                for line in log.read_text(encoding="utf-8").splitlines():
                    if "evidence" in line and any(
                        word in line for word in ("Error", "failed", "error", "spawn", "stderr")
                    ):
                        print(line)
        names = {path.stem for path in (plugin / "agents").glob("*.md")}
        assert names and {f"legacyforge:{name}" for name in names} <= set(init.get("agents", [])), (
            "plugin agent discovery failed",
            init.get("agents", []),
        )
        assert {"name": "plugin:legacyforge:evidence", "status": "connected"} in init.get(
            "mcp_servers", []
        ), ("plugin MCP connection failed", init.get("mcp_servers", []))
        assert "mcp__plugin_legacyforge_evidence__search_knowledge" in init.get("tools", [])
        print(
            f"PASS Claude Code plugin schema, {len(names)} agent profiles and connected read-only MCP"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--claude", default="claude")
    args = parser.parse_args()
    smoke(args.bundle, args.claude)
