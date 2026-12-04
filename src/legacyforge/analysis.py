"""Conservative source graph for exported IBM i members. No source is executed."""

import re
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal

from .contracts import Edge, Location, Model, Symbol
from .knowledge import Knowledge
from .readers import SECRET
from .workspace import InputError, digest

COBOL = {".cbl", ".cob", ".cobol", ".cblle", ".sqlcbl", ".sqlcblle"}
COPIES = {".cpy", ".copy"}
CL = {".cl", ".clp", ".clle"}
VERSION = "lexer-1"
LEX = re.compile(
    r"""(?P<comment>/\*.*?(?:\*/|\Z)|\*>[^\n]*|--[^\n]*)|(?P<quote>'(?:''|[^'\n])*'|"(?:""|[^"\n])*")|(?P<word>[\w$#@&-]+)|(?P<punct>[^\s])""",
    re.DOTALL,
)


class Graph(Model):
    version: str = VERSION
    hashes: dict[str, str]
    symbols: list[Symbol]
    edges: list[Edge]
    warnings: list[str]


def location(start, end=None):
    return Location(start=start, end=end or start, unit="line")


def lex(text, fixed):
    lines = []
    for line in text.splitlines():
        if fixed:
            ind = line[6:7]
            line = "" if ind in {"*", "/", "D", "d"} else line[7:72]
        lines.append(line)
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


def parse_member(workspace, path, format):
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
                    r"^(?:[ 0-9]{6})[ *-/dD](?:\s*identification\s+division|\s*\d\d\s)",
                    line,
                    re.IGNORECASE,
                )
                for line in text.splitlines()
            )
            and not re.search(r">>\s*source\s+format\s+(?:is\s+)?free", text, re.IGNORECASE)
        )
    )
    tokens = lex(text, fixed) + [("", 0, "")] * 6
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
    start = 1
    refs = []
    warnings = []
    sql = ext == ".sql"
    for i, (word, line, typ) in enumerate(tokens[:-6]):
        nxt, nline, nt = tokens[i + 1]
        if typ != "word":
            continue
        if word == "PROGRAM-ID" and nxt == "." and cobol:
            if start != 1 or any(x[0] == "PROGRAM-ID" for x in tokens[:i]):
                raise InputError("multiple program units in one member are unsupported")
            name = tokens[i + 2][0].strip("\"'")
            start = line
        if word == "EXEC" and nxt == "SQL":
            sql = True
        if word == "END-EXEC":
            sql = False
        if sql and word in {"FROM", "JOIN", "UPDATE", "INTO", "CALL", "INCLUDE"}:
            if word == "INTO" and (i == 0 or tokens[i - 1][0] != "INSERT"):
                continue
            if nt != "word" or not nxt or nxt.startswith("&"):
                continue
            value = nxt
            last = nline
            if tokens[i + 2][0] in {".", "/"} and tokens[i + 3][2] == "word":
                value += tokens[i + 2][0] + tokens[i + 3][0]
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
            refs.append(
                (
                    word.lower(),
                    value,
                    "program" if word == "CALL" else "copybook",
                    line,
                    nline,
                    word == "CALL" and nt != "quote",
                )
            )
        elif ext in CL and word == "CALL":
            j = i + 3 if nxt == "PGM" and tokens[i + 2][0] == "(" else i + 1
            value, last, _ = tokens[j]
            if tokens[j + 1][0] == "/":
                value += "/" + tokens[j + 2][0]
                last = tokens[j + 2][1]
            refs.append(("cl-call", value.strip("\"'"), "program", line, last, "&" in value))
    if cobol and any(line[6:7] == "-" for line in text.splitlines()) and fixed:
        warnings.append(f"{path}: continued literals require manual review")
    symbol = Symbol(
        id=path,
        project=workspace.project,
        name=name,
        kind=kind,
        path=path,
        location=location(start),
    )
    return digest(data), symbol, refs, warnings, len(data)


def analyze(engine: Knowledge, paths: list[str], format: Literal["auto", "fixed", "free"] = "auto"):
    if not 1 <= len(paths) <= 500 or format not in {"auto", "fixed", "free"}:
        raise InputError("invalid analysis scope or format")
    hashes, symbols, raw, warnings = {}, {}, {}, []
    total_bytes = 0
    for path in sorted(set(paths)):
        sha, symbol, refs, notes, size = parse_member(engine.workspace, path, format)
        total_bytes += size
        if total_bytes > 16 * 1024**2:
            raise InputError("analysis scope exceeds 16 MiB")
        hashes[path], symbols[path], raw[path] = sha, symbol, refs
        warnings.extend(notes)
    names = defaultdict(list)
    for symbol in symbols.values():
        names[symbol.kind, symbol.name].append(symbol.id)
    edges = []
    for path, refs in raw.items():
        for kind, name, role, start, end, dynamic in refs:
            targets = [] if dynamic else names[role, name]
            target = targets[0] if len(targets) == 1 else None
            confidence = (
                "unresolved"
                if not target
                else "inferred"
                if kind.startswith("sql-")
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
    graph = Graph(hashes=hashes, symbols=list(symbols.values()), edges=edges, warnings=warnings)
    with engine.connect(write=True) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS graph(id INTEGER PRIMARY KEY, payload TEXT NOT NULL)"
        )
        db.execute("INSERT OR REPLACE INTO graph VALUES(1,?)", (graph.model_dump_json(),))
    return graph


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


def impact(graph: Graph, name: str):
    matches = [s for s in graph.symbols if s.id == name or s.name == name.upper()]
    if len(matches) != 1:
        raise InputError("unknown or ambiguous symbol; use the indexed path")
    target = matches[0].id
    inbound = defaultdict(set)
    for e in graph.edges:
        if e.target:
            inbound[e.target].add(e.source)
    seen = {target}
    queue = deque([target])
    while queue:
        for dependent in sorted(inbound[queue.popleft()]):
            if dependent not in seen:
                seen.add(dependent)
                queue.append(dependent)
    direct = inbound[target] - {target}
    return {
        "target": target,
        "direct": sorted(direct),
        "transitive": sorted(seen - direct - {target}),
        "evidence": [e.model_dump() for e in graph.edges if e.target in seen and e.source in seen],
        "unresolved": [e.model_dump() for e in graph.edges if not e.target],
        "source_hashes": graph.hashes,
        "analysis_version": graph.version,
        "warnings": graph.warnings + ["Static snapshot; unresolved calls can add dependents."],
    }
