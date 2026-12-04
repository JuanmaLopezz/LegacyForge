"""Install the bundled project files into a new local directory."""

import shutil
import tempfile
from pathlib import Path

from pydantic import TypeAdapter

from .contracts import Identifier, RelativePath
from .workspace import InputError, checked

PARTS = (
    "agents",
    ".claude/agents",
    "standards",
    "templates",
    "config/project_config.yaml",
    "examples/demo",
    "AGENTS.md",
    "CLAUDE.md",
)


def create_kit(workspace, name):
    TypeAdapter(Identifier).validate_python(name)
    TypeAdapter(RelativePath).validate_python(name)
    dest = checked(workspace.root, (name,))
    if dest.exists():
        raise InputError("kit destination already exists")
    source = Path(__file__).parent / "kit"
    if not source.is_dir():
        source = Path(__file__).resolve().parents[2]  # Editable checkout
    with tempfile.TemporaryDirectory(dir=workspace.root) as tmp:
        stage = Path(tmp) / "kit"
        for item in PARTS:
            target = stage / item
            target.parent.mkdir(parents=True, exist_ok=True)
            original = source / item
            if original.is_dir():
                # Copy only documents, source examples and guides from this kit.
                for path in sorted(original.rglob("*")):
                    if path.is_file() and path.suffix in {
                        ".md",
                        ".cbl",
                        ".clle",
                        ".cpy",
                        ".clp",
                        ".sql",
                    }:
                        out = target / path.relative_to(original)
                        out.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(path, out)
            else:
                shutil.copyfile(original, target)
        (stage / ".gitignore").write_text(
            ".legacyforge/\nworkspaces/\n.env*\n*.local.yaml\n", encoding="utf-8"
        )
        stage.rename(dest)
    return {"directory": name, "example": "examples/demo"}
