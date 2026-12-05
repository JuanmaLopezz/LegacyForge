"""Build a Claude Code plugin ZIP from a locally built LegacyForge wheel."""

import argparse
import json
import re
import tomllib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def build(wheel: Path, version: str):
    destination = wheel.parent / f"legacyforge-claude-{version}.zip"
    kit = "legacyforge/kit/"
    prefix = kit + ".claude/agents/"
    manifest = {
        "name": "legacyforge",
        "version": version,
        "description": "Local IBM i engineering profiles and read-only evidence tools.",
        "mcpServers": {
            "evidence": {
                "command": "legacyforge",
                "args": ["mcp", "--plugin-project"],
            }
        },
    }
    files = {".claude-plugin/plugin.json": json.dumps(manifest, indent=2) + "\n"}
    with ZipFile(wheel) as package:
        for name in ("LICENSE", "NOTICE"):
            path = next(p for p in package.namelist() if p.endswith(f".dist-info/licenses/{name}"))
            files[name] = package.read(path)
        for path in package.namelist():
            if not path.startswith(prefix) or not path.endswith(".md"):
                continue
            name = path.removeprefix(prefix)
            if not re.fullmatch(r"[a-z0-9-]+\.md", name):
                raise ValueError("unexpected Claude agent filename")
            profile = kit + "agents/" + name.replace("-", "_")
            adapter = (
                package.read(path)
                .decode("utf-8")
                .replace("mcp__legacyforge__", "mcp__plugin_legacyforge_evidence__")
            )
            header, _ = adapter[4:].split("\n---\n", 1)
            files["agents/" + name] = f"---\n{header}\n---\n\n" + package.read(profile).decode(
                "utf-8"
            )
    if not any(path.startswith("agents/") for path in files):
        raise ValueError("wheel contains no agents")
    with ZipFile(destination, "w") as archive:
        for path, content in sorted(files.items()):
            archive.writestr(ZipInfo(path), content, compress_type=ZIP_DEFLATED)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    with (root / "pyproject.toml").open("rb") as stream:
        version = tomllib.load(stream)["project"]["version"]
    wheel = args.dist / f"legacyforge-{version}-py3-none-any.whl"
    print(build(wheel, version))


if __name__ == "__main__":
    main()
