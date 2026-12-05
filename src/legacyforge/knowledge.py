"""SQLite is authoritative for documents, content, locations and revisions."""

import json
import re
import sqlite3
from contextlib import closing, contextmanager
from itertools import islice
from pathlib import Path

from pydantic import ValidationError

from .contracts import Document, Hit, Location, Reference
from .readers import SUPPORTED, chunks
from .workspace import MAX_FILE, InputError, NotFound, Workspace, digest

SCHEMA = """
CREATE TABLE IF NOT EXISTS content (
    key TEXT PRIMARY KEY, sha TEXT NOT NULL, encoding TEXT NOT NULL, kind TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY, path TEXT UNIQUE NOT NULL, version INTEGER NOT NULL,
    key TEXT REFERENCES content(key), updated TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS chunks (
    id TEXT PRIMARY KEY, key TEXT NOT NULL REFERENCES content(key) ON DELETE CASCADE,
    position INTEGER NOT NULL, location TEXT NOT NULL, text TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS chunk_content ON chunks(key,position);
CREATE INDEX IF NOT EXISTS document_content ON documents(key);
CREATE TABLE IF NOT EXISTS uploads (
    document_id TEXT PRIMARY KEY REFERENCES documents(id), source BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS vector_state (
    singleton INTEGER PRIMARY KEY CHECK(singleton=1), generation INTEGER NOT NULL,
    synced INTEGER NOT NULL, model TEXT
);
INSERT OR IGNORE INTO vector_state VALUES(1,0,-1,NULL);
CREATE TABLE IF NOT EXISTS embedding_vectors (
    chunk_id TEXT PRIMARY KEY REFERENCES chunks(id) ON DELETE CASCADE,
    vector BLOB NOT NULL
);
CREATE VIRTUAL TABLE IF NOT EXISTS terms USING fts5(text, content=chunks, content_rowid=rowid);
CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
    UPDATE vector_state SET generation=generation+1;
    INSERT INTO terms(rowid,text) VALUES(new.rowid,new.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
    UPDATE vector_state SET generation=generation+1;
    INSERT INTO terms(terms,rowid,text) VALUES('delete',old.rowid,old.text);
END;
"""
COLUMNS = (
    """d.id document_id,d.path,d.version,c.sha sha256,c.kind,c.encoding,d.updated updated_utc"""
)
JOIN = """ FROM documents d JOIN content c ON c.key=d.key """
HITS = COLUMNS + ",k.id chunk_id,k.location,k.text"
CHUNKS = JOIN + " JOIN chunks k ON k.key=c.key "


class Knowledge:
    def __init__(self, workspace: Workspace):
        self.workspace = workspace

    @contextmanager
    def connect(self, write=False):
        path = self.workspace.state_file("catalog.sqlite")
        for suffix in ("-wal", "-shm", "-journal"):
            self.workspace.state_file("catalog.sqlite" + suffix)
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
        elif not path.is_file():
            raise InputError("project index is missing")
        uri = path.as_uri() + ("?mode=rwc" if write else "?mode=ro")
        with closing(sqlite3.connect(uri, uri=True, timeout=30)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys=ON")
            if write:
                db.executescript(SCHEMA)
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db

    def _document(self, row):
        return Document(
            project=self.workspace.project,
            **{
                k: row[k]
                for k in (
                    "document_id",
                    "path",
                    "version",
                    "sha256",
                    "kind",
                    "encoding",
                    "updated_utc",
                )
            },
        )

    def _hit(self, row, strategy, score):
        ref = Reference(
            document=self._document(row),
            chunk_id=row["chunk_id"],
            location=Location.model_validate_json(row["location"]),
        )
        return Hit(reference=ref, text=row["text"], score=score, strategy=strategy)

    def ingest(self, name: str, encoding="utf-8-sig") -> Document:
        if Path(name).suffix.lower() not in SUPPORTED:
            raise InputError("unsupported document format")
        return self._index(name, self.workspace.read(name), encoding, upload=False)

    def upload(self, filename: str, data: bytes, encoding="utf-8-sig") -> Document:
        try:
            parts = self.workspace.source_parts(filename)
        except ValidationError:
            raise InputError("invalid document name") from None
        if len(parts) != 1 or len(filename.encode()) > 255:
            raise InputError("expected a single document name")
        if len(data) > MAX_FILE:
            raise InputError("file exceeds input limit")
        # Virtual project-relative name; never a destination on the host filesystem.
        return self._index(".uploads/" + filename, data, encoding, upload=True)

    def source_bytes(self, doc: Document) -> bytes:
        if doc.project != self.workspace.project:
            raise InputError("document outside project")
        if not doc.path.startswith(".uploads/"):
            return self.workspace.read(doc.path)
        with self.connect() as db:
            row = db.execute(
                "SELECT source FROM uploads WHERE document_id=?", (doc.document_id,)
            ).fetchone()
            if row is None:
                raise InputError("upload unavailable")
            return row[0]

    def _index(self, name: str, data: bytes, encoding: str, *, upload: bool) -> Document:
        kind = Path(name).suffix.lower()
        if kind not in SUPPORTED:
            raise InputError("unsupported document format")
        sha = digest(data)
        key = digest(json.dumps([sha, kind, encoding, "chunk-v1"]).encode())
        doc_id = digest(json.dumps([self.workspace.project, name]).encode())
        with self.connect(write=True) as db:
            if not db.execute("SELECT 1 FROM content WHERE key=?", (key,)).fetchone():
                db.execute("INSERT INTO content VALUES(?,?,?,?)", (key, sha, encoding, kind))
                try:
                    parsed = iter(chunks(name, data, encoding))
                    pos = 0
                    while batch := list(islice(parsed, 128)):
                        db.executemany(
                            "INSERT INTO chunks VALUES(?,?,?,?,?)",
                            [
                                (
                                    digest(f"{key}:{pos + i}".encode()),
                                    key,
                                    pos + i,
                                    loc.model_dump_json(),
                                    txt,
                                )
                                for i, (loc, txt) in enumerate(batch)
                            ],
                        )
                        pos += len(batch)
                    if not pos:
                        raise InputError("source has no extractable text")
                except InputError:
                    raise
                except Exception:  # noqa: BLE001 - parser diagnostics can contain document text
                    raise InputError("document parsing failed") from None
            revision = db.execute(
                """INSERT INTO documents VALUES(?,?,1,?,CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET key=excluded.key, version=version+1,
                updated=CURRENT_TIMESTAMP WHERE documents.key IS NOT excluded.key""",
                (doc_id, name, key),
            )
            if upload and revision.rowcount:
                db.execute("INSERT OR REPLACE INTO uploads VALUES(?,?)", (doc_id, data))
            self._prune(db)
            row = db.execute("SELECT " + COLUMNS + JOIN + " WHERE d.id=?", (doc_id,)).fetchone()
            return self._document(row)

    @staticmethod
    def _prune(db):
        db.execute(
            "DELETE FROM content WHERE NOT EXISTS (SELECT 1 FROM documents d WHERE d.key=content.key)"
        )

    def delete(self, document_id: str):
        with self.connect(write=True) as db:
            cursor = db.execute(
                "UPDATE documents SET key=NULL WHERE id=? AND key IS NOT NULL", (document_id,)
            )
            if not cursor.rowcount:
                raise NotFound("unknown document")
            db.execute("DELETE FROM uploads WHERE document_id=?", (document_id,))
            self._prune(db)

    def documents(self, limit=50, offset=0):
        if not 1 <= limit <= 100 or offset < 0:
            raise InputError("invalid pagination")
        with self.connect() as db:
            rows = db.execute(
                "SELECT " + COLUMNS + JOIN + " ORDER BY d.path LIMIT ? OFFSET ?", (limit, offset)
            )
            return [self._document(row) for row in rows]

    def chunk(self, document_id: str, chunk_id: str):
        with self.connect() as db:
            row = db.execute(
                "SELECT " + HITS + CHUNKS + " WHERE d.id=? AND k.id=?", (document_id, chunk_id)
            ).fetchone()
            if not row:
                raise NotFound("unknown or superseded reference")
            return self._hit(row, "lookup", 1.0)

    def search(self, query: str, limit=5, document_id: str | None = None, *, max_bytes=16000):
        if (
            not query.strip()
            or len(query) > 1000
            or not 1 <= limit <= 50
            or not 1 <= max_bytes <= 65536
        ):
            raise InputError("invalid search bounds")
        tokens = list(dict.fromkeys(re.findall(r"[^\W_]+", query, re.UNICODE)))[:32]
        if not tokens:
            return []
        expression = " OR ".join('"' + token + '"' for token in tokens)
        sql = (
            "SELECT "
            + HITS
            + ",terms.rank AS score"
            + CHUNKS
            + " JOIN terms ON terms.rowid=k.rowid WHERE terms MATCH ?"
        )
        params = [expression]
        if document_id is not None:
            sql += " AND d.id=?"
            params.append(document_id)
        with self.connect() as db:
            rows = db.execute(
                sql + " ORDER BY terms.rank,d.path,k.position LIMIT ?", (*params, limit)
            )
            result = []
            for row in rows:
                hit = self._hit(row, "fts5", -row["score"])
                size = len(hit.model_dump_json().encode())
                if size > max_bytes:
                    break
                result.append(hit)
                max_bytes -= size
            return result
