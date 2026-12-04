"""Token-based declarations and operations with conservative source spans."""

import re

DIRECTIVE = re.compile(
    r"\s*>>\s*SOURCE\s+(?:FORMAT\s+)?(?:IS\s+)?(FREE|FIXED)\s*\.?\s*$", re.IGNORECASE
)
FIXED_LINE = re.compile(r"^[ 0-9]{6}[ Dd*/-]")
NAME = re.compile(r"[A-Z0-9][A-Z0-9_-]*\Z")
LEVEL = re.compile(r"(?:0[1-9]|[1-4][0-9]|66|77|78|88)\Z")
VERBS = {
    "ACCEPT",
    "ADD",
    "CALL",
    "CLOSE",
    "COMPUTE",
    "CONTINUE",
    "DELETE",
    "DISPLAY",
    "DIVIDE",
    "EVALUATE",
    "EXIT",
    "GOBACK",
    "GO",
    "IF",
    "INITIALIZE",
    "INSPECT",
    "MOVE",
    "MULTIPLY",
    "OPEN",
    "PERFORM",
    "READ",
    "RETURN",
    "REWRITE",
    "SEARCH",
    "SET",
    "START",
    "STOP",
    "STRING",
    "SUBTRACT",
    "UNSTRING",
    "WRITE",
    "ELSE",
    "END-IF",
    "END-PERFORM",
    "END-EXEC",
}


def source_lines(text, fixed):
    """Keep physical line numbers across comments, continuation and format switches."""
    for physical in text.splitlines():
        line = physical[7:72] if fixed else physical
        if fixed and physical[6:7] in {"*", "/", "D", "d", "-"}:
            yield ""
            continue
        directive = DIRECTIVE.fullmatch(physical) or DIRECTIVE.fullmatch(line)
        if not directive and FIXED_LINE.match(physical) and physical[6] == " ":
            directive = DIRECTIVE.fullmatch(physical[7:72])
        if directive:
            fixed = directive[1].upper() == "FIXED"
            yield ""
        else:
            yield line


def inspect(tokens, path, project, location, symbol_model, edge_model):
    symbols, operations = [], []
    layout = []
    groups = []
    file_record = None
    division = ""
    sql = False
    last_line = 0
    for i, (word, line, typ) in enumerate(tokens[:-6]):
        nxt, nline, next_type = tokens[i + 1]
        first = line != last_line
        last_line = line
        if typ != "word":
            continue
        if word == "EXEC" and nxt == "SQL":
            sql = True
        if word == "END-EXEC":
            sql = False
        if sql:
            if word in {"COMMIT", "ROLLBACK"}:
                operations.append((word.lower(), word, line, line))
            continue
        kind, name = None, word
        if nxt == "DIVISION" and word in {"IDENTIFICATION", "ENVIRONMENT", "DATA", "PROCEDURE"}:
            division = word
            kind = "division"
        elif word == "PROGRAM-ID" and nxt == "." and tokens[i + 2][2] in {"word", "quote"}:
            kind, name = "program-id", tokens[i + 2][0].strip("\"'")
            nline = tokens[i + 2][1]
        elif nxt == "SECTION" and first:
            kind = "section"
        elif first and division == "PROCEDURE" and nxt == "." and NAME.fullmatch(word):
            if word not in VERBS and word not in {"DECLARATIVES", "END-DECLARATIVES"}:
                kind = "paragraph"
        elif first and LEVEL.fullmatch(word) and division in {"DATA", ""} and next_type == "word":
            kind, name = "data-item", nxt
        elif word in {"FD", "SD", "SELECT"} and first:
            kind = {"FD": "file-description", "SD": "sort-description", "SELECT": "file-control"}[
                word
            ]
            name = tokens[i + 2][0] if nxt == "OPTIONAL" else nxt
        if kind and NAME.fullmatch(name):
            end = nline if kind != "paragraph" else line
            symbol = symbol_model(
                id=f"{path}:{line}:{i}",
                project=project,
                name=name,
                kind=kind,
                path=path,
                location=location(line, end),
            )
            symbols.append(symbol)
            if kind in {"section", "division", "file-description", "sort-description"}:
                groups.clear()
                file_record = symbol if kind in {"file-description", "sort-description"} else None
            if kind == "data-item":
                level = int(word)
                if level in {1, 77}:
                    groups.clear()
                if level not in {66, 78}:
                    while groups and groups[-1][0] >= level:
                        groups.pop()
                    parent = groups[-1][1] if groups else file_record if level == 1 else None
                    if parent:
                        layout.append(
                            edge_model(
                                source=symbol.id,
                                target=parent.id,
                                kind="layout-parent",
                                expression=parent.name,
                                location=symbol.location,
                                confidence="confirmed",
                            )
                        )
                    if level != 88:
                        groups.append((level, symbol))

        if word == "PROCEDURE" and nxt == "DIVISION":
            # USING and RETURNING on a PROCEDURE header, before its terminal period.
            modes = {"USING": "parameter", "RETURNING": "returning"}
            mode = None
            for value, at, category in tokens[i + 2 : i + 130]:
                if value == "." or not value:
                    break
                if value in modes:
                    mode = modes[value]
                elif (
                    mode
                    and category == "word"
                    and value not in {"BY", "REFERENCE", "VALUE", "CONTENT"}
                ):
                    operations.append((mode, value, at, at))
        if word == "MOVE" and tokens[i + 2][0] == "TO" and tokens[i + 3][0] == "RETURN-CODE":
            operations.append(("return-code", nxt, line, tokens[i + 3][1]))
        if (
            word == "PERFORM"
            and next_type == "word"
            and not nxt.isdigit()
            and nxt not in VERBS | {"UNTIL", "VARYING", "WITH", "FOREVER", "TEST"}
            and tokens[i + 2][0] != "TIMES"
        ):
            operations.append(("perform", nxt, line, nline))
            if tokens[i + 2][0] in {"THRU", "THROUGH"}:
                operations.append(("perform-through", tokens[i + 3][0], line, tokens[i + 3][1]))
        if word in {"READ", "START", "WRITE", "REWRITE", "DELETE", "CLOSE"} and next_type == "word":
            operations.append(("file-" + word.lower(), nxt, line, nline))
        if (
            word == "OPEN"
            and nxt in {"INPUT", "OUTPUT", "I-O", "EXTEND"}
            and tokens[i + 2][2] == "word"
        ):
            operations.append(
                ("file-open-" + nxt.lower(), tokens[i + 2][0], line, tokens[i + 2][1])
            )

    by_name = {}
    for symbol in symbols:
        by_name.setdefault((symbol.kind, symbol.name), []).append(symbol.id)
    edges = []
    for kind, name, start, end in operations:
        if not name or end < start:
            continue
        if kind.startswith("perform"):
            matches = by_name.get(("paragraph", name), []) + by_name.get(("section", name), [])
        elif kind.startswith("file-"):
            matches = by_name.get(("file-description", name), [])
        elif kind in {"parameter", "returning"}:
            matches = by_name.get(("data-item", name), [])
        else:
            matches = []
        edges.append(
            edge_model(
                source=path,
                target=matches[0] if len(matches) == 1 else None,
                kind=kind,
                expression=name,
                location=location(start, end),
                confidence="inferred"
                if len(matches) == 1
                else "unresolved"
                if kind.startswith(("perform", "file-"))
                else "confirmed",
            )
        )
    return symbols, edges + layout
