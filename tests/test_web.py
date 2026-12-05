import os
import shutil
import sqlite3
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from legacyforge.knowledge import Knowledge
from legacyforge.web import create_app, serve
from legacyforge.workspace import MAX_FILE, InputError, Workspace

WRITE = "synthetic-writer-" + "0" * 32
READ = "synthetic-reader-" + "1" * 32
ADMIN = {"Authorization": "Bearer " + WRITE}
READER = {"Authorization": "Bearer " + READ}
BASE = "/api/v1"


@pytest.fixture
def service(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "alpha"))
    with TestClient(create_app(engine, WRITE, READ), base_url="http://localhost") as app:
        yield engine, app


def put(app, name, data, auth=ADMIN):
    return app.post(
        BASE + "/documents",
        params={"filename": name},
        content=data,
        headers={**auth, "Content-Type": "application/octet-stream"},
    )


def test_rest_roundtrip(service, tmp_path):
    engine, app = service
    assert app.get("/health").json() == {"status": "ok"}
    assert app.get(BASE + "/documents").status_code == 401
    assert app.get(BASE + "/project", headers=READER).json()["access"] == "read"
    assert put(app, "guide.md", b"ignored", READER).status_code == 403
    original = put(app, "guide.md", b"liquidation").json()
    assert original["version"] == 1 and not (tmp_path / "guide.md").exists()
    assert put(app, "guide.md", b"liquidation").json() == original
    assert put(app, "guide.md", b"\xff").status_code == 422
    hit = app.post(BASE + "/search", json={"query": "liquidation"}, headers=READER).json()[0]
    doc = original["document_id"]
    item = f"{BASE}/documents/{doc}"
    excerpt = item + "/chunks/" + hit["reference"]["chunk_id"]
    assert app.get(excerpt, headers=READER).json()["text"] == "liquidation"
    assert engine.source_bytes(engine.documents()[0]) == b"liquidation"
    other = Knowledge(Workspace(tmp_path, "beta"))
    with TestClient(create_app(other, WRITE), base_url="http://localhost") as second:
        assert second.get(item, headers=ADMIN).status_code == 404
    changed = put(app, "guide.md", b"settlement").json()
    assert changed["document_id"] == doc and changed["version"] == 2
    assert app.get(excerpt, headers=ADMIN).status_code == 404
    assert app.delete(item, headers=ADMIN).status_code == 409
    assert app.delete(item + "?confirm=true", headers=READER).status_code == 403
    assert app.delete(item + "?confirm=true", headers=ADMIN).status_code == 204
    assert app.get(item, headers=ADMIN).status_code == 404
    with engine.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM uploads").fetchone()[0] == 0


def test_rest_limits(service):
    _, app = service
    for name in ("../note.md", "area/note.md", ".env", "config.local.yaml", "note.exe"):
        assert put(app, name, b"demo").status_code == 422
    assert put(app, "large.txt", b"a" * (MAX_FILE + 1)).status_code == 413
    response = app.post(
        BASE + "/documents?filename=large.txt",
        headers={**ADMIN, "Content-Type": "application/octet-stream"},
        content=(b"x" * 65536 for _ in range(129)),
    )
    assert response.status_code == 413
    assert (
        app.post(
            BASE + "/search", json={"query": "x", "project": "other"}, headers=ADMIN
        ).status_code
        == 422
    )
    assert (
        app.post(BASE + "/search", json={"query": "x", "limit": 51}, headers=ADMIN).status_code
        == 422
    )
    assert app.get("/health", headers={"Host": "untrusted.invalid"}).status_code == 400
    assert (
        "access-control-allow-origin"
        not in app.get("/health", headers={"Origin": "http://elsewhere.invalid"}).headers
    )


def test_native_serve_rejects_container_bind(monkeypatch, tmp_path):
    engine = Knowledge(Workspace(tmp_path, "local"))
    monkeypatch.setattr(Path, "is_file", lambda self: False)
    with pytest.raises(InputError, match="requires a container runtime"):
        serve(engine, 8765, container=True)


def test_uploaded_document_supports_ticket_review(service, tmp_path):
    from legacyforge.analysis import analyze
    from legacyforge.workflows import ticket_context, workflow

    engine, app = service
    src = tmp_path / "src"
    shutil.copytree(Path(__file__).resolve().parents[1] / "examples/demo/src", src)
    analyze(engine, [p.relative_to(tmp_path).as_posix() for p in src.iterdir()])
    doc = put(app, "guide.md", b"Settlement batch specification.").json()
    result = workflow(engine, "LF-E1", "LEDGER", "settlement")
    assert result["status"] == "proposed" and result["references"][0]["document"] == doc
    assert ticket_context(engine, "LF-E1") == result


def test_legacy_catalog_upgrade(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "old"))
    (tmp_path / "local.md").write_text("legacy", encoding="utf-8")
    old = engine.ingest("local.md")
    with sqlite3.connect(engine.workspace.state_file("catalog.sqlite")) as db:
        db.execute("DROP TABLE uploads")
    with TestClient(create_app(engine, WRITE), base_url="http://localhost") as app:
        assert (
            app.get(BASE + "/documents", headers=ADMIN).json()[0]["document_id"] == old.document_id
        )
        assert put(app, "local.md", b"uploaded").json()["document_id"] != old.document_id


@pytest.mark.skipif("LEGACYFORGE_TEST_MODEL" not in os.environ, reason="local model required")
def test_rest_semantic_search(tmp_path):
    pytest.importorskip("onnxruntime")
    pytest.importorskip("tokenizers")
    pytest.importorskip("numpy")
    from legacyforge.vectors import Encoder, Vectors

    engine = Knowledge(Workspace(tmp_path, "semantic"))
    index = Vectors(engine, Encoder(Path(os.environ["LEGACYFORGE_TEST_MODEL"])))
    with TestClient(
        create_app(engine, WRITE, READ, vectors=index), base_url="http://localhost"
    ) as app:
        doc = put(app, "bank.md", b"El saldo de la cuenta bancaria.").json()
        put(app, "recipe.md", b"Una receta para hornear pan.")
        assert index.rebuild() == 2
        for strategy in ("semantic", "hybrid"):
            result = app.post(
                BASE + "/search",
                headers=READER,
                json={"query": "bank account balance", "strategy": strategy},
            )
            assert result.json()[0]["reference"]["document"] == doc


def test_rest_semantic_with_fixture_encoder(tmp_path):
    from legacyforge.vectors import Vectors

    class FixtureEncoder:
        identity = "rest-fixture-v1"

        def encode(self, texts):
            return [[1.0, 0.0] if "saldo" in text else [0.0, 1.0] for text in texts]

    engine = Knowledge(Workspace(tmp_path, "semantic"))
    index = Vectors(engine, FixtureEncoder())
    with TestClient(
        create_app(engine, WRITE, READ, vectors=index), base_url="http://localhost"
    ) as app:
        doc = put(app, "bank.md", b"saldo").json()
        put(app, "recipe.md", b"pan")
        assert index.rebuild() == 2
        for strategy in ("semantic", "hybrid"):
            response = app.post(
                BASE + "/search",
                headers=READER,
                json={"query": "saldo", "strategy": strategy},
            )
            assert response.status_code == 200
            assert response.json()[0]["reference"]["document"] == doc
