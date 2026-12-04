"""Confinement for one operator-selected project directory."""

import os
import stat
from hashlib import sha256
from pathlib import Path

from pydantic import TypeAdapter

from .contracts import Identifier, RelativePath

MAX_FILE = 8 * 1024 * 1024
PRIVATE = {"secrets", "credentials", "node_modules", "__pycache__", "workspaces"}


class InputError(ValueError):
    """Invalid or unavailable project input."""


class NotFound(InputError):
    """The requested document or citation is absent from this project."""


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def is_link(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 1024)


def checked(root: Path, parts: tuple[str, ...]) -> Path:
    path = root
    for part in parts:
        if part in {"", ".", ".."} or Path(part).name != part or Path(part).drive:
            raise InputError("invalid project path component")
        path /= part
        try:
            if is_link(path):
                raise InputError("links and reparse points are excluded")
        except FileNotFoundError:
            pass
    return path


class Workspace:
    def __init__(self, root: Path, project: str):
        self.root = root.resolve(strict=True)
        if not self.root.is_dir():
            raise InputError("project root must be a directory")
        self.project = TypeAdapter(Identifier).validate_python(project)
        # A digest also avoids Windows device names and case-insensitive ID collisions.
        self.state = checked(self.root, (".legacyforge", digest(project.encode())))

    def state_file(self, name: str) -> Path:
        return checked(self.root, (*self.state.relative_to(self.root).parts, name))

    @staticmethod
    def source_parts(name: str) -> tuple[str, ...]:
        name = TypeAdapter(RelativePath).validate_python(name)
        parts = tuple(name.split("/"))
        for part in parts:
            lower = part.casefold()
            if (
                lower.startswith(".")
                or lower in PRIVATE
                or ".local." in lower
                or any(word in lower for word in ("credential", "secret", "private_key"))
            ):
                raise InputError("excluded source path")
        return parts

    def source(self, name: str) -> Path:
        return checked(self.root, self.source_parts(name))

    def read(self, name: str) -> bytes:
        path = self.source(name)
        if not path.is_file() or path.stat().st_size > MAX_FILE:
            raise InputError("missing, oversized or non-regular file")
        with path.open("rb") as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise InputError("not a regular file")
            data = stream.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            raise InputError("file exceeds input limit")
        return data
