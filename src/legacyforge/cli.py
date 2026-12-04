"""Local document retrieval and impact analysis for IBM i projects."""

import argparse
import json
import os
import sqlite3
import sys
from importlib.metadata import version
from pathlib import Path

from pydantic import ValidationError

from .analysis import DIALECTS
from .client import context
from .knowledge import Knowledge
from .workflows import CASES
from .workspace import InputError, Workspace


def parser():
    cli = argparse.ArgumentParser(prog="legacyforge", description=__doc__)
    cli.add_argument("--version", action="version", version=version("legacyforge"))
    cli.add_argument("--root", type=Path, default=Path.cwd(), help="authorized project directory")
    cli.add_argument("--project", default="demo", help="local project identifier")
    cmds = cli.add_subparsers(dest="command", required=True)
    for name in ("init", "doctor", "status"):
        cmds.add_parser(name)
    mcp = cmds.add_parser("mcp")
    mcp.add_argument("--model", type=Path, help="trusted local encoder")
    mcp.add_argument(
        "--plugin-project", action="store_true", help="use explicit plugin environment scope"
    )
    answer = cmds.add_parser("answer", help="generate a cited extract from local evidence")
    answer.add_argument("query")
    answer.add_argument("--provider", choices=["ollama", "openai", "anthropic"], required=True)
    answer.add_argument("--model", required=True)
    answer.add_argument(
        "--allow-cloud", action="store_true", help="send query and excerpts to the selected API"
    )
    answer.add_argument("--context-bytes", type=int, default=8192)
    answer.add_argument("--langfuse", action="store_true", help="send metrics to local Langfuse")
    serve = cmds.add_parser("serve", help="start the optional local web interface")
    serve.add_argument("--port", type=int, default=8765)
    serve.add_argument(
        "--model", type=Path, help="trusted local encoder for a prepared vector index"
    )
    serve.add_argument(
        "--container", action="store_true", help="listen on the isolated container network"
    )
    index = cmds.add_parser("index")
    index.add_argument("paths", nargs="+", help="explicit project-relative source paths")
    index.add_argument("--encoding", default="utf-8-sig")
    search = cmds.add_parser("search")
    search.add_argument("query")
    search.add_argument("--limit", type=int, default=5)
    search.add_argument("--strategy", choices=["fts5", "semantic", "hybrid"], default="fts5")
    search.add_argument("--model", type=Path)
    search.add_argument("--document-id")
    cmds.add_parser("vectors").add_argument("--model", type=Path, required=True)
    delete = cmds.add_parser("delete", help="preview removal of an indexed document")
    delete.add_argument("document_id")
    delete.add_argument("--confirm", action="store_true", help="commit this index change")
    cmds.add_parser("kit", help="create a fresh project with profiles and a demo").add_argument(
        "name"
    )
    analyze = cmds.add_parser("analyze", help="replace the graph with this explicit source set")
    analyze.add_argument("paths", nargs="+")
    analyze.add_argument("--format", choices=["auto", "fixed", "free"], default="auto")
    analyze.add_argument("--dialect", choices=DIALECTS, default="ibmi")
    cmds.add_parser("impact").add_argument("symbol")
    graph = cmds.add_parser("graph", help="inspect current declarations and references in a member")
    graph.add_argument("path")
    graph.add_argument("--offset", type=int, default=0)
    graph.add_argument("--limit", type=int, default=50)
    ticket = cmds.add_parser("workflow")
    ticket.add_argument("ticket")
    ticket.add_argument("symbol")
    ticket.add_argument("query")
    review = cmds.add_parser("review", help="prepare an evidence-bound review ticket")
    review.add_argument("ticket")
    review.add_argument("--case", required=True, choices=CASES)
    review.add_argument("--symbol")
    review.add_argument("--query")
    return cli


def run(args, engine):
    if args.command == "answer":
        from .generation import answer

        return answer(engine, args)
    if args.command == "serve":
        if not 1 <= args.port <= 65535:
            raise InputError("port must be between 1 and 65535")
        try:
            from .web import serve
        except ModuleNotFoundError as exc:
            raise InputError("install legacyforge[web] to run the local API") from exc
        return serve(engine, args.port, args.container, args.model)
    if args.command == "kit":
        from .kit import create_kit

        return create_kit(engine.workspace, args.name)
    if args.command in {"workflow", "review"}:
        from .workflows import workflow

        return workflow(engine, args.ticket, args.symbol, args.query, getattr(args, "case", None))
    if args.command in {"analyze", "impact", "graph"}:
        from .analysis import analyze, describe, impact, load_graph
        from .workflows import current_source

        if args.command == "analyze":
            graph = analyze(engine, args.paths, args.format, args.dialect)
            return {
                "symbols": len(graph.symbols),
                "edges": len(graph.edges),
                "declarations": len(graph.declarations),
                "operations": len(graph.operations),
                "dialect": graph.dialect,
                "warnings": graph.warnings,
            }
        graph = load_graph(engine)
        if args.command == "graph":
            current_source(engine, graph, args.path)
            return describe(graph, args.path, args.offset, args.limit)
        return impact(graph, args.symbol)
    if args.command == "doctor":
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE VIRTUAL TABLE probe USING fts5(text)")
        return {"python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version, "fts5": True}
    if args.command == "init":
        with engine.connect(write=True):
            pass
        return context(engine)
    if args.command == "status":
        return context(engine)
    if args.command == "index":
        return [engine.ingest(p, args.encoding).model_dump() for p in args.paths]
    if args.command == "delete":
        if not args.confirm:
            from .client import document

            return {
                "preview": document(engine, args.document_id).model_dump(),
                "next_action": "Repeat with --confirm to remove this document from the index.",
            }
        engine.delete(args.document_id)
        return {"deleted": args.document_id}
    if args.command == "mcp":
        from .mcp_server import build_server

        vectors = None
        if args.model:
            from .vectors import Encoder, Vectors

            vectors = Vectors(engine, Encoder(args.model))
        build_server(engine, vectors).run(transport="stdio")
        return None
    if args.command == "search" and args.strategy == "fts5":
        hits = engine.search(args.query, args.limit, args.document_id)
    else:
        if not args.model:
            raise InputError("supply a trusted local --model directory")
        from .vectors import Encoder, Vectors

        index = Vectors(engine, Encoder(args.model))
        if args.command == "vectors":
            return {"indexed_vectors": index.rebuild()}
        hits = index.search(
            args.query, args.limit, document_id=args.document_id, hybrid=args.strategy == "hybrid"
        )
    return [h.model_dump() for h in hits]


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "mcp" and args.plugin_project:
            root = Path(os.environ.get("LEGACYFORGE_PROJECT_ROOT", ""))
            if not root.is_absolute():
                raise InputError("set LEGACYFORGE_PROJECT_ROOT to an authorized absolute directory")
            args.root = root
            args.project = os.environ.get("LEGACYFORGE_PROJECT_ID", "demo")
        result = run(args, Knowledge(Workspace(args.root, args.project)))
    except (ValueError, OSError, sqlite3.Error, ImportError) as exc:
        message = (
            str(exc)
            if isinstance(exc, InputError)
            else "Invalid input or unavailable local dependency, path or index"
        )
        if isinstance(exc, ValidationError):
            message = "Invalid project identifier, path or field"
        print(
            json.dumps(
                {"status": "error", "errors": [{"code": "invalid_request", "message": message}]}
            ),
            file=sys.stderr,
        )
        return 2
    if result is not None:
        print(json.dumps({"status": "ok", "data": result}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
