"""Evidence-bound impact/design tickets; writes require the CLI workflow command."""

import itertools
import json
import tempfile
from pathlib import Path

from pydantic import TypeAdapter

from .analysis import impact, load_graph
from .contracts import Identifier, RelativePath, Step
from .workspace import InputError, checked, digest


def current_source(engine, graph, path):
    if path not in graph.hashes:
        raise InputError("source outside the analyzed snapshot")
    data = engine.workspace.read(path)
    if digest(data) != graph.hashes[path]:
        raise InputError("source changed; refresh the analysis")
    return data.decode("utf-8-sig")


def validate(engine, graph, path):
    text = current_source(engine, graph, path)
    findings = []
    suffix = Path(path).suffix.lower()
    if suffix in {".cbl", ".cob", ".cblle", ".sqlcblle"}:
        from .analysis import lex

        words = [word for word, _, typ in lex(text, False) if typ == "word"]
        if "PROGRAM-ID" not in words:
            findings.append("program-id-missing")
    sql_checks = []
    if suffix == ".sql":
        from .analysis import lex

        sql_checks = ["select-wildcard"]
        tokens = [word for word, _, _ in lex(text, False)]
        if ("SELECT", "*") in itertools.pairwise(tokens):
            findings.append("select-wildcard")
    return {
        "path": path,
        "sha256": graph.hashes[path],
        "checks": ["snapshot-sha256"]
        + (["program-id-present"] if suffix in {".cbl", ".cob", ".cblle", ".sqlcblle"} else [])
        + sql_checks,
        "findings": findings,
        "compiled": False,
    }


def ticket_dir(engine, ticket):
    TypeAdapter(Identifier).validate_python(ticket)
    TypeAdapter(RelativePath).validate_python(ticket)
    return checked(engine.workspace.root, ("workspaces", engine.workspace.state.name, ticket))


def ticket_context(engine, ticket):
    folder = ticket_dir(engine, ticket)
    path = checked(
        engine.workspace.root, (*folder.relative_to(engine.workspace.root).parts, "manifest.json")
    )
    if not path.is_file() or path.stat().st_size > 64_000:
        raise InputError("ticket unavailable")
    data = json.loads(path.read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or data.get("project") != engine.workspace.project
        or data.get("ticket") != ticket
    ):
        raise InputError("ticket identity mismatch")
    return data


def workflow(engine, ticket, symbol, query):
    destination = ticket_dir(engine, ticket)
    if destination.exists():
        raise InputError("ticket already exists; choose a new ticket for a revision")
    graph = load_graph(engine)
    report = impact(graph, symbol)
    for path in graph.hashes:
        current_source(engine, graph, path)
    findings = [
        validate(engine, graph, path)
        for path in [report["target"], *report["direct"], *report["transitive"]]
    ]
    hits = engine.search(query, 3)
    for h in hits:
        doc = h.reference.document
        if digest(engine.workspace.read(doc.path)) != doc.sha256:
            raise InputError("knowledge source changed; reindex before creating a ticket")
        if engine.chunk(doc.document_id, h.reference.chunk_id).reference != h.reference:
            raise InputError("citation changed; retry")
    # Only the selected primary excerpt supports this initial design brief.
    primary = hits[:1]
    uncertainty = list(report["warnings"])
    if not primary:
        uncertainty.append(
            "No se encontró evidencia funcional. Solicitar una fuente antes de diseñar."
        )
    artifacts = {
        "impact.json": report,
        "sources.json": [h.model_dump() for h in primary],
        "checks.json": findings,
    }
    failed = any(f["findings"] for f in findings)
    ready = bool(primary) and not failed
    steps = [
        Step(agent="lider_tecnico", requires=[], status="validated", artifact="impact.json"),
        Step(
            agent="analista_programador",
            requires=["impact.json", "sources.json"],
            status="proposed" if ready else "blocked",
            artifact="design.md",
        ),
        Step(
            agent="estandares",
            requires=["impact.json"],
            status="blocked" if failed else "validated",
            artifact="checks.json",
        ),
        Step(agent="qa", requires=["checks.json", "design.md"], status="pending"),
        Step(agent="seguridad", requires=["design.md"], status="pending"),
    ]
    manifest = {
        "project": engine.workspace.project,
        "ticket": ticket,
        "inputs": {"symbol": symbol, "query": query},
        "status": "proposed" if ready else "blocked",
        "steps": [s.model_dump() for s in steps],
        "references": [h.reference.model_dump() for h in primary],
        "warnings": uncertainty,
        "artifacts": [*artifacts, "design.md"],
        "human_approval": "pending",
        "ibmi_execution": "pending",
        "next_action": "Revisar el diseño y ejecutar el plan en el entorno de prueba autorizado.",
    }
    design = [
        "# Propuesta de diseño",
        "",
        f"Objeto del cambio: `{report['target']}`.",
        "",
        "## Alcance revisado",
        "",
    ]
    for s in [report["target"], *report["direct"], *report["transitive"]]:
        design.append(f"- `{s}`")
    for edge in report["evidence"]:
        action = {
            "copy": "comparar el layout y las posiciones del registro",
            "call": "contrastar parámetros y contrato de retorno",
            "cl-call": "verificar la invocación del trabajo y su tratamiento de errores",
        }
        design.append(
            f"- `{edge['source']}:{edge['location']['start']}` → `{edge['target']}`: "
            + action.get(edge["kind"], "verificar la referencia y sus datos de entrada")
            + "."
        )
    design += ["", "## Evidencia funcional", ""]
    if primary:
        h = primary[0]
        ref = h.reference
        design.extend(
            [
                f"Fuente `{ref.document.path}`, {ref.location.unit} {ref.location.start}–{ref.location.end}, fragmento `{ref.chunk_id}`.",
                "",
            ]
        )
        # Indented code blocks keep source Markdown, links and HTML inert.
        design += ["    " + line for line in h.text.splitlines()]
    else:
        design.append(uncertainty[-1])
    design += [
        "",
        "## Intervención propuesta",
        "",
        "Revisar el contrato del objeto objetivo y contrastar cada consumidor directo con las ubicaciones de impact.json. Actualizar conjuntamente las interfaces que cambien.",
        "",
        "## Prueba de aceptación",
        "",
        "Ejecutar el caso nominal y los límites del dato modificado en cada consumidor directo. Repetir el flujo desde los dependientes transitivos y comparar con una ejecución de referencia. Registrar resultados y aprobación del responsable.",
    ]
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "ticket"
        stage.mkdir()
        for filename, payload in {**artifacts, "manifest.json": manifest}.items():
            (stage / filename).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        (stage / "design.md").write_text("\n".join(design) + "\n", encoding="utf-8")
        stage.rename(destination)
    return manifest
