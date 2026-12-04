"""Read-only operations shared by the local client interfaces."""

from .knowledge import COLUMNS, JOIN, Knowledge
from .workspace import InputError, NotFound


def retrieve(engine, query, limit, document_id, strategy, vectors=None):
    if strategy == "fts5":
        return engine.search(query, limit, document_id)
    if strategy in {"semantic", "hybrid"} and vectors is not None:
        return vectors.search(query, limit, document_id=document_id, hybrid=strategy == "hybrid")
    raise InputError("search strategy unavailable for this server")


def document(engine: Knowledge, document_id: str):
    with engine.connect() as db:
        row = db.execute("SELECT " + COLUMNS + JOIN + " WHERE d.id=?", (document_id,)).fetchone()
        if row is None:
            raise NotFound("unknown document")
        return engine._document(row)


def context(engine: Knowledge):
    with engine.connect() as db:
        count = db.execute("SELECT count(*) FROM documents WHERE key IS NOT NULL").fetchone()[0]
        chunks = db.execute("SELECT count(*) FROM chunks").fetchone()[0]
        return {"project": engine.workspace.project, "documents": count, "chunks": chunks}
