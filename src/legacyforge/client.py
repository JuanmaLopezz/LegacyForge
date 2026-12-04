"""Read-only operations shared by CLI and the local MCP server."""

from .knowledge import COLUMNS, JOIN, Knowledge
from .workspace import InputError


def document(engine: Knowledge, document_id: str):
    with engine.connect() as db:
        row = db.execute("SELECT " + COLUMNS + JOIN + " WHERE d.id=?", (document_id,)).fetchone()
        if row is None:
            raise InputError("unknown document")
        return engine._document(row)


def context(engine: Knowledge):
    with engine.connect() as db:
        count = db.execute("SELECT count(*) FROM documents WHERE key IS NOT NULL").fetchone()[0]
        chunks = db.execute("SELECT count(*) FROM chunks").fetchone()[0]
        return {"project": engine.workspace.project, "documents": count, "chunks": chunks}
