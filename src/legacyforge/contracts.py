"""Versioned boundary models shared by local tools and client adapters."""

from pathlib import PureWindowsPath
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator


def relative_path(value: str) -> str:
    parts = value.split("/")
    if any(
        not p or p in {".", ".."} or p.endswith((" ", ".")) or PureWindowsPath(p).is_reserved()
        for p in parts
    ):
        raise ValueError("expected a relative file path with safe components")
    if any(ord(c) < 32 or c in '<>:"|?*\\' for c in value):
        raise ValueError("invalid file path")
    return value


RelativePath = Annotated[str, Field(min_length=1, max_length=1024), AfterValidator(relative_path)]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
Positive = Annotated[int, Field(ge=1)]
Confidence = Literal["confirmed", "inferred", "unresolved", "unsupported"]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class Location(Model):
    start: Positive
    end: Positive
    unit: Literal["line", "row", "page", "paragraph"]
    sheet: str | None = None

    @model_validator(mode="after")
    def check_range(self):
        if self.end < self.start:
            raise ValueError("reversed location range")
        return self


class Document(Model):
    project: Identifier
    document_id: Digest
    path: RelativePath
    sha256: Digest
    version: Positive
    kind: str
    encoding: str
    updated_utc: str
    status: Literal["indexed"] = "indexed"


class Reference(Model):
    document: Document
    chunk_id: Digest
    location: Location


class Hit(Model):
    reference: Reference
    text: str
    score: float
    strategy: str


class Symbol(Model):
    id: str
    project: Identifier
    kind: str
    name: str
    path: RelativePath
    location: Location


class Edge(Model):
    source: str
    target: str | None = None
    kind: str
    expression: str
    location: Location
    confidence: Confidence


class Step(Model):
    agent: str
    requires: list[str]
    status: Literal["proposed", "validated", "pending", "blocked"]
    artifact: RelativePath | None = None


class ToolError(Model):
    code: str
    message: str


class Outcome(Model):
    status: Literal["ok", "partial", "error"]
    evidence: list[Reference] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    uncertainty: list[str] = Field(default_factory=list)
    next_action: str | None = None
    errors: list[ToolError] = Field(default_factory=list)
