"""Conservative source graph for exported IBM i members. No source is executed."""

import re
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal

from pydantic import Field

from . import cobol as syntax
from .contracts import Edge, Location, Model, Symbol
from .knowledge import Knowledge
from .readers import SECRET
from .workspace import InputError, digest

COBOL = {".cbl", ".cob", ".cobol", ".cblle", ".sqlcbl", ".sqlcblle"}
COPIES = {".cpy", ".copy"}
CL = {".cl", ".clp", ".clle"}
VERSION = "lexer-2"
DIALECTS = ("ibmi", "gnucobol", "enterprise")
LEX = re.compile(
    r"""(?P<comment>/\*.*?(?:\*/|\Z)|\*>[^\n]*|--[^\n]*)|(?P<quote>'(?:''|[^'\n])*'|"(?:""|[^"\n])*")|(?P<pseudo>==.*?(?:==|\Z))|(?P<word>[\w$#@&-]+)|(?P<punct>[^\s])""",
    re.DOTALL,
)


class Graph(Model):
    version: str = VERSION
    hashes: dict[str, str]
    symbols: list[Symbol]
    edges: list[Edge]
    warnings: list[str]
    dialect: str = "ibmi"
    declarations: list[Symbol] = Field(default_factory=list)
    operations: list[Edge] = Field(default_factory=list)


def location(start, end=None):
    return Location(start=start, end=end or start, unit="line")


def lex(text, fixed, source_format=False):
    lines = syntax.source_lines(text, fixed) if fixed or source_format else text.splitlines()
    body = "\n".join(lines)
    pos, line = 0, 1
    result = []
    for match in LEX.finditer(body):
        line += body.count("\n", pos, match.start())
        value = match[0]
        if match.lastgroup != "comment":
            result.append((value.upper(), line, match.lastgroup))
        line += value.count("\n")
        pos = match.end()
    return result


def parse_member(workspace, path, format, dialect):
    data = workspace.read(path)
    if len(data) > 1024 * 1024:
        raise InputError("source member exceeds analysis limit")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError:
        raise InputError("export code as UTF-8 before analysis") from None
    if SECRET.search(text):
        raise InputError("excluded source content")
    ext = Path(path).suffix.lower()
    cobol = ext in COBOL | COPIES
    if not cobol and ext not in CL | {".sql", ".pf", ".lf", ".dspf", ".dds"}:
        raise InputError("unsupported analysis format")
    fixed = cobol and (
        format == "fixed"
        or (
            format == "auto"
            and any(
                re.match(
                    r"^[ 0-9]{6}[ Dd](?:\s*(?:identification|id)\s+division|\s*\d\d\s|\s*program-id)",
                    line,
                    re.IGNORECASE,
                )
                for line in text.splitlines()
            )
        )
    )
    tokens = lex(text, fixed, cobol) + [("", 0, "")] * 6
    name = Path(path).stem.upper()
    kind = (
        "copybook"
        if ext in COPIES
        else "file"
        if ext in {".dds", ".pf", ".lf", ".dspf"}
        else "unit"
        if ext == ".sql"
        else "program"
    )
    start = None
    refs = []
    warnings = []
    standalone_operations = []
    sql = ext == ".sql"
    for i, (word, line, typ) in enumerate(tokens[:-6]):
        nxt, nline, nt = tokens[i + 1]
        if typ != "word":
            continue
        if word == "PROGRAM-ID" and nxt == "." and cobol:
            if start is not None:
                raise InputError("multiple program units in one member are unsupported")
            name = tokens[i + 2][0].strip("\"'")
            start = line
        if word == "EXEC" and nxt == "SQL":
            sql = True
        if word == "END-EXEC":
            sql = False
        if ext == ".sql" and word == "CREATE":
            j = i + 3 if nxt == "OR" and tokens[i + 2][0] == "REPLACE" else i + 1
            object_kind, _, _ = tokens[j]
            if object_kind in {"PROCEDURE", "TABLE", "VIEW"} and tokens[j + 1][2] in {
                "word",
                "quote",
            }:
                # The export filename identifies the unit even when the DDL contains several objects.
                value = tokens[j + 1][0].strip("\"'")
                end = tokens[j + 1][1]
                if tokens[j + 2][0] == "." and tokens[j + 3][2] in {"word", "quote"}:
                    value = tokens[j + 3][0].strip("\"'")
                    end = tokens[j + 3][1]
                if name == value:
                    kind = "procedure" if object_kind == "PROCEDURE" else "file"
                    start = line
                standalone_operations.append(
                    Edge(
                        source=path,
                        kind="sql-create-" + object_kind.lower(),
                        expression=value,
                        location=location(line, end),
                        confidence="confirmed",
                    )
                )
        if ext == ".sql" and word in {"COMMIT", "ROLLBACK"} and nxt in {".", ";", "", "WORK", "TO"}:
            standalone_operations.append(
                Edge(
                    source=path,
                    kind=word.lower(),
                    expression=word,
                    location=location(line),
                    confidence="confirmed",
                )
            )
        if sql and word in {"FROM", "JOIN", "UPDATE", "INTO", "CALL", "INCLUDE"}:
            if word == "INTO" and (i == 0 or tokens[i - 1][0] != "INSERT"):
                continue
            if nt not in {"word", "quote"} or not nxt or nxt.startswith("&"):
                continue
            value = nxt.strip("\"'")
            last = nline
            separators = {".", "/"} if dialect == "ibmi" else {"."}
            if (
                tokens[i + 2][0] in separators
                and tokens[i + 3][2] in {"word", "quote"}
                and tokens[i + 2][1] == tokens[i + 3][1] == nline
            ):
                value += tokens[i + 2][0] + tokens[i + 3][0].strip("\"'")
                last = tokens[i + 3][1]
            role = "copybook" if word == "INCLUDE" else "procedure" if word == "CALL" else "file"
            refs.append(
                (
                    "include" if word == "INCLUDE" else "sql-" + word.lower(),
                    value,
                    role,
                    line,
                    last,
                    False,
                )
            )
        elif cobol and word in {"CALL", "COPY"} and nt in {"quote", "word"}:
            value = nxt.strip("\"'")
            if word == "COPY" and dialect == "gnucobol" and Path(value).suffix.lower() in COPIES:
                value = value[: -len(Path(value).suffix)]
            reference_kind = word.lower()
            j = i + 2
            if (
                word == "COPY"
                and tokens[j][0] in {"OF", "IN"}
                and tokens[j + 1][2] in {"word", "quote"}
            ):
                library, nline, _ = tokens[j + 1]
                value = library.strip("\"'") + "/" + value
                j += 2
            if word == "COPY" and tokens[j][0] == "REPLACING":
                reference_kind = "copy-replacing"
                nline = tokens[j][1]
            refs.append(
                (
                    reference_kind,
                    value,
                    "program" if word == "CALL" else "copybook",
                    line,
                    nline,
                    word == "CALL" and nt != "quote",
                )
            )
        elif ext in CL and word in {"CALL", "DCLF", "RCVF", "SNDF", "SNDRCVF"}:
            clause = "PGM" if word == "CALL" else "FILE"
            j = i + 3 if nxt == clause and tokens[i + 2][0] == "(" else i + 1
            if (
                tokens[j][2] not in {"quote", "word"}
                or tokens[j][1] != line
                or (word not in {"CALL", "DCLF"} and j == i + 1)
            ):
                continue
            value, last, _ = tokens[j]
            if tokens[j + 1][0] == "/":
                value += "/" + tokens[j + 2][0]
                last = tokens[j + 2][1]
            refs.append(
                (
                    "cl-" + word.lower(),
                    value.strip("\"'"),
                    "program" if word == "CALL" else "file",
                    line,
                    last,
                    "&" in value,
                )
            )
        elif cobol and not sql and word == "ASSIGN" and nt == "word":
            j = i + 2 if nxt == "TO" else i + 1
            device, _, _ = tokens[j]
            if dialect == "ibmi" and device.startswith(("WORKSTATION-", "DATABASE-", "PRINTER-")):
                value = device.split("-", 1)[1]
                if value:
                    refs.append(("assign-device", value, "file", line, tokens[j][1], False))
    if cobol and any(
        syntax.FIXED_LINE.match(line) and line[6] == "-" for line in text.splitlines()
    ):
        warnings.append(f"{path}: continued literals require manual review")
    symbol = Symbol(
        id=path,
        project=workspace.project,
        name=name,
        kind=kind,
        path=path,
        location=location(start or 1),
    )
    declarations, operations = (
        syntax.inspect(tokens, path, workspace.project, location, Symbol, Edge)
        if cobol
        else ([], [])
    )
    return (
        digest(data),
        symbol,
        refs,
        warnings,
        len(data),
        declarations,
        operations + standalone_operations,
    )


def analyze(
    engine: Knowledge,
    paths: list[str],
    format: Literal["auto", "fixed", "free"] = "auto",
    dialect: str = "ibmi",
):
    if (
        not 1 <= len(paths) <= 500
        or format not in {"auto", "fixed", "free"}
        or dialect not in DIALECTS
    ):
        raise InputError("invalid analysis scope or format")
    hashes, symbols, raw, warnings = {}, {}, {}, []
    total_bytes = 0
    declarations, operations = [], []
    for path in sorted(set(paths)):
        sha, symbol, refs, notes, size, local, uses = parse_member(
            engine.workspace, path, format, dialect
        )
        total_bytes += size
        if total_bytes > 16 * 1024**2:
            raise InputError("analysis scope exceeds 16 MiB")
        hashes[path], symbols[path], raw[path] = sha, symbol, refs
        warnings.extend(notes)
        declarations.extend(local)
        operations.extend(uses)
    names = defaultdict(list)
    for symbol in symbols.values():
        names[symbol.kind, symbol.name].append(symbol.id)
        parent = Path(symbol.path).parent.name.upper()
        if parent:
            for qualifier in ("/", "."):
                names[symbol.kind, parent + qualifier + symbol.name].append(symbol.id)
    edges = []
    for path, refs in raw.items():
        for kind, name, role, start, end, dynamic in refs:
            targets = [] if dynamic else names[role, name]
            target = targets[0] if len(targets) == 1 else None
            confidence = (
                "unresolved"
                if not target
                else "inferred"
                if kind.startswith("sql-") or kind == "assign-device" or "/" in name
                else "confirmed"
            )
            edges.append(
                Edge(
                    source=path,
                    target=target,
                    kind=kind,
                    expression=name,
                    location=location(start, end),
                    confidence=confidence,
                )
            )
    graph = Graph(
        hashes=hashes,
        symbols=list(symbols.values()),
        edges=edges,
        warnings=warnings,
        dialect=dialect,
        declarations=declarations,
        operations=operations,
    )
    with engine.connect(write=True) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS graph(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)"
        )
        db.execute("INSERT OR REPLACE INTO graph VALUES(1,?)", (graph.model_dump_json(),))
    return graph


def describe(graph, path, offset=0, limit=50):
    if path not in graph.hashes:
        raise InputError("source outside the analyzed snapshot")
    if not 0 <= offset or not 1 <= limit <= 100:
        raise InputError("invalid graph pagination")
    local_ids = {symbol.id for symbol in graph.declarations if symbol.path == path}
    entries = [
        {"category": category, **item.model_dump()}
        for category, items in (
            ("unit", graph.symbols),
            ("declaration", graph.declarations),
            ("dependency", graph.edges),
            ("operation", graph.operations),
        )
        for item in items
        if (
            item.source in local_ids or item.source == path
            if isinstance(item, Edge)
            else item.path == path
        )
    ]
    entries.sort(key=lambda item: item["location"]["start"])
    return {
        "path": path,
        "sha256": graph.hashes[path],
        "dialect": graph.dialect,
        "analysis_version": graph.version,
        "total": len(entries),
        "entries": entries[offset : offset + limit],
    }


def load_graph(engine):
    with engine.connect() as db:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE name='graph'").fetchone():
            raise InputError("run analyze with the project source paths")
        graph = Graph.model_validate_json(
            db.execute("SELECT payload FROM graph WHERE id=1").fetchone()[0]
        )
    if graph.version != VERSION:
        raise InputError("refresh analysis after a parser change")
    return graph


def reachable(adjacency, target):
    seen = {target}
    queue = deque([target])
    while queue:
        for node in adjacency[queue.popleft()]:
            if node not in seen:
                seen.add(node)
                queue.append(node)
    return seen


def impact(graph: Graph, name: str):
    matches = [s for s in graph.symbols if s.id == name or s.name == name.upper()]
    if len(matches) != 1:
        raise InputError("unknown or ambiguous symbol; use the indexed path")
    target = matches[0].id
    inbound = defaultdict(set)
    outbound = defaultdict(set)
    for e in graph.edges:
        if e.target:
            inbound[e.target].add(e.source)
            outbound[e.source].add(e.target)
    seen = reachable(inbound, target)
    peers = seen & reachable(outbound, target)
    direct = inbound[target] - {target}
    return {
        "target": target,
        "direct": sorted(direct),
        "transitive": sorted(seen - direct - {target}),
        "cycle_members": sorted(peers) if len(peers) > 1 or target in outbound[target] else [],
        "evidence": [e.model_dump() for e in graph.edges if e.target in seen and e.source in seen],
        "unresolved": [e.model_dump() for e in graph.edges if not e.target],
        "source_hashes": graph.hashes,
        "analysis_version": graph.version,
        "warnings": graph.warnings + ["Static snapshot; unresolved calls can add dependents."],
    }
