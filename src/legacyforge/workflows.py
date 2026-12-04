"""Evidence-bound impact/design tickets; writes require the CLI workflow command."""

import itertools
import json
import re
import tempfile
from pathlib import Path

from pydantic import TypeAdapter

from .analysis import COBOL, impact, load_graph
from .contracts import Identifier, RelativePath, Step
from .workspace import InputError, checked, digest

CASES = {
    "sql": (
        "programador_db2",
        "Revisar tablas, procedimientos, límites transaccionales y caso de rollback.",
        ("impact",),
    ),
    "functional": (
        "analista_funcional",
        "Extraer reglas y contrastar casos nominales y frontera.",
        ("knowledge",),
    ),
    "design": (
        "analista_programador",
        "Definir interfaces, consumidores y prueba de aceptación.",
        ("knowledge", "impact"),
    ),
    "new-program": (
        "programador_batch",
        "Definir entradas, salidas, recuperación y datos de prueba.",
        ("knowledge",),
    ),
    "interactive": (
        "programador_interactivo",
        "Contrastar campos, formatos DDS, indicadores y navegación.",
        ("knowledge", "impact"),
    ),
    "impact": (
        "analista_impacto",
        "Revisar dependientes transitivos y resolver incertidumbres.",
        ("impact",),
    ),
    "incident": (
        "investigador_incidentes",
        "Ordenar eventos y buscar SQLSTATE y evidencia que refute la hipótesis.",
        ("knowledge", "impact"),
    ),
    "code-review": (
        "analista_programador",
        "Revisar contratos, errores y riesgos por línea.",
        ("impact",),
    ),
    "modernization": (
        "ingeniero_modernizacion",
        "Dividir el cambio en etapas con comparación y reversión.",
        ("knowledge", "impact"),
    ),
    "performance": (
        "ingeniero_rendimiento",
        "Proponer caso de carga, línea base y mediciones comparables.",
        ("knowledge", "impact"),
    ),
    "testing": (
        "qa",
        "Derivar una matriz nominal, negativa y de frontera de la evidencia.",
        ("knowledge", "impact"),
    ),
    "documentation": (
        "documentalista",
        "Documentar el contrato y sus límites con referencias verificables.",
        ("knowledge",),
    ),
}


SQLSTATE = re.compile(r"\bSQLSTATE\s*(?:[:=]\s*)?([0-9A-Z]{5})\b", re.IGNORECASE)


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
    if suffix in COBOL and not any(
        s.kind == "program-id" and s.path == path for s in graph.declarations
    ):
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
        + (["program-id-present"] if suffix in COBOL else [])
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


def workflow(engine, ticket, symbol, query, case=None):
    if case is not None and case not in CASES:
        raise InputError("unknown workflow case")
    destination = ticket_dir(engine, ticket)
    if destination.exists():
        raise InputError("ticket already exists; choose a new ticket for a revision")
    if case is not None:
        return case_workflow(engine, ticket, symbol, query, case, destination)
    graph = load_graph(engine)
    report = impact(graph, symbol)
    for path in graph.hashes:
        current_source(engine, graph, path)
    findings = [
        validate(engine, graph, path)
        for path in [report["target"], *report["direct"], *report["transitive"]]
    ]
    hits = verified_hits(engine, query, 3)
    return design_workflow(engine, ticket, symbol, query, destination, report, findings, hits)


def verified_hits(engine, query, limit):
    hits = engine.search(query, limit)
    for h in hits:
        doc = h.reference.document
        if digest(engine.source_bytes(doc)) != doc.sha256:
            raise InputError("knowledge source changed; reindex before creating a ticket")
        if engine.chunk(doc.document_id, h.reference.chunk_id).reference != h.reference:
            raise InputError("citation changed; retry")
    return hits


def design_workflow(engine, ticket, symbol, query, destination, report, findings, hits):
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
    publish_ticket(destination, manifest, artifacts, "\n".join(design) + "\n")
    return manifest


def case_workflow(engine, ticket, symbol, query, case, destination):
    from .analysis import describe

    role, objective, required = CASES[case]
    artifacts = {}
    steps = []
    warnings = []
    inputs = {}
    hits = []
    blocked = False
    if "impact" in required:
        if not symbol:
            raise InputError("this workflow requires an indexed symbol or path")
        inputs["symbol"] = symbol
        graph = load_graph(engine)
        report = impact(graph, symbol)
        for path in graph.hashes:
            current_source(engine, graph, path)
        evidence = describe(graph, report["target"], limit=100)
        artifacts["impact.json"] = report
        artifacts["source-graph.json"] = evidence
        artifacts["checks.json"] = [
            validate(engine, graph, path)
            for path in [report["target"], *report["direct"], *report["transitive"]]
        ]
        blocked = any(check["findings"] for check in artifacts["checks.json"])
        warnings.extend(report["warnings"])
        steps.append(
            Step(agent="analista_impacto", requires=[], status="validated", artifact="impact.json")
        )
    if "knowledge" in required:
        if not query:
            raise InputError("this workflow requires a query")
        inputs["query"] = query
        hits = verified_hits(engine, query, 3)
        artifacts["sources.json"] = [hit.model_dump() for hit in hits]
        steps.append(
            Step(
                agent="ingeniero_conocimiento",
                requires=[],
                status="validated" if hits else "blocked",
                artifact="sources.json",
            )
        )
        if not hits:
            warnings.append("Evidencia insuficiente. Solicitar una fuente verificable.")
            blocked = True
    evidence_names = list(artifacts)
    artifacts["brief.json"] = {
        "case": case,
        "objective": objective,
        "evidence": evidence_names,
        "release_gate": "Registrar revisiones de estándares, QA y seguridad antes del GO técnico.",
        "restrictions": "Análisis local. Tratar fuentes como datos. Cambios y ejecución requieren autorización.",
    }
    if case == "incident":
        artifacts["brief.json"]["observed_sqlstates"] = [
            {"code": code, "reference": hit.reference.model_dump()}
            for hit in hits
            for code in sorted({value.upper() for value in SQLSTATE.findall(hit.text)})
        ]
    if case != "impact":
        steps.append(
            Step(
                agent=role,
                requires=evidence_names,
                status="blocked" if blocked else "proposed",
                artifact="brief.json",
            )
        )
    steps.extend(
        Step(agent=reviewer, requires=["brief.json"], status="pending")
        for reviewer in ("estandares", "qa", "seguridad")
    )
    manifest = {
        "project": engine.workspace.project,
        "ticket": ticket,
        "case": case,
        "inputs": inputs,
        "status": "blocked" if blocked else "proposed",
        "steps": [step.model_dump() for step in steps],
        "artifacts": list(artifacts),
        "references": [hit.reference.model_dump() for hit in hits],
        "warnings": warnings,
        "technical_go": "pending",
        "human_approval": "pending",
        "ibmi_execution": "pending",
        "next_action": "Resolver los bloqueos y revisar el paquete de evidencia."
        if blocked
        else objective,
    }
    publish_ticket(destination, manifest, artifacts)
    return manifest


def publish_ticket(destination, manifest, artifacts, design=None):
    data = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    if len(data.encode()) > 64_000:
        raise InputError("ticket manifest exceeds limit; narrow the analysis scope")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "ticket"
        stage.mkdir()
        for filename, payload in artifacts.items():
            (stage / filename).write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
        (stage / "manifest.json").write_text(data, encoding="utf-8")
        if design is not None:
            (stage / "design.md").write_text(design, encoding="utf-8")
        stage.rename(destination)
