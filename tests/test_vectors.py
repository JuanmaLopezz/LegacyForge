import os
from pathlib import Path

import pytest

from legacyforge.knowledge import Knowledge
from legacyforge.vectors import Encoder, Vectors
from legacyforge.workspace import InputError, Workspace

class FixtureEncoder:
    identity = "a" * 64

    def encode(self, texts):
        return [[1.0, 0.0] if "saldo" in t else [0.0, 1.0] for t in texts]


def test_model_change_can_retry_after_encoder_failure(tmp_path):
    class Broken(FixtureEncoder):
        identity = "b" * 64

        def encode(self, texts):
            raise RuntimeError("interrupted")

    engine = Knowledge(Workspace(tmp_path, "project"))
    (tmp_path / "a.md").write_text("saldo", encoding="utf-8")
    engine.ingest("a.md")
    original = Vectors(engine, FixtureEncoder())
    original.rebuild()
    with pytest.raises(RuntimeError):
        Vectors(engine, Broken()).rebuild()
    assert original.search("saldo")[0].text == "saldo"
    replacement = FixtureEncoder()
    replacement.identity = Broken.identity
    rebuilt = Vectors(engine, replacement)
    assert rebuilt.rebuild() == 1 and rebuilt.search("saldo")[0].text == "saldo"


def test_vector_reconciliation(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "alpha"))
    for name in ("saldo", "archivo"):
        (tmp_path / f"{name}.md").write_text(name, encoding="utf-8")
        engine.ingest(f"{name}.md")
    index = Vectors(engine, FixtureEncoder())
    assert index.rebuild() == 2
    hit = index.search("saldo", hybrid=True)[0]
    archive = next(d for d in engine.documents() if d.path == "archivo.md")
    assert index.search("saldo", document_id=archive.document_id)[0].text == "archivo"
    assert hit.text == "saldo" and hit.strategy == "hybrid"
    engine.delete(hit.reference.document.document_id)
    with pytest.raises(InputError):
        index.search("saldo")
    assert index.rebuild() == 1 and index.search("saldo")[0].text == "archivo"


@pytest.mark.skipif("LEGACYFORGE_TEST_MODEL" not in os.environ, reason="local model required")
def test_real_multilingual_model(tmp_path):
    pytest.importorskip("onnxruntime")
    pytest.importorskip("tokenizers")
    pytest.importorskip("numpy")
    engine = Knowledge(Workspace(tmp_path, "alpha"))
    for name, text in [
        ("cuenta", "El saldo de la cuenta bancaria."),
        ("cocina", "Una receta para hornear pan."),
    ]:
        (tmp_path / f"{name}.md").write_text(text, encoding="utf-8")
        engine.ingest(f"{name}.md")
    index = Vectors(engine, Encoder(Path(os.environ["LEGACYFORGE_TEST_MODEL"])))
    assert index.rebuild() == 2
    assert index.search("bank account balance")[0].reference.document.path == "cuenta.md"


def test_legacy_index_requires_rebuild_and_persists(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "alpha"))
    (tmp_path / "a.md").write_text("saldo", encoding="utf-8")
    engine.ingest("a.md")
    with engine.connect(write=True) as db:
        db.execute(
            "UPDATE vector_state SET model=?, synced=generation", (FixtureEncoder.identity,)
        )
    index = Vectors(engine, FixtureEncoder())
    with pytest.raises(InputError, match="requires rebuild"):
        index.search("saldo")
    assert index.rebuild() == 1
    reopened = Vectors(Knowledge(Workspace(tmp_path, "alpha")), FixtureEncoder())
    assert reopened.search("saldo")[0].text == "saldo"
    assert reopened.rebuild() == 1
    other = Knowledge(Workspace(tmp_path, "beta"))
    other.ingest("a.md")
    with pytest.raises(InputError, match="requires rebuild"):
        Vectors(other, FixtureEncoder()).search("saldo")


def test_failed_rebuild_is_atomic_and_rejects_bad_vectors(tmp_path):
    class Invalid(FixtureEncoder):
        identity = "c" * 64

        def encode(self, texts):
            return [[float("nan"), 1.0] for _ in texts]

    engine = Knowledge(Workspace(tmp_path, "alpha"))
    (tmp_path / "a.md").write_text("saldo", encoding="utf-8")
    engine.ingest("a.md")
    original = Vectors(engine, FixtureEncoder())
    original.rebuild()
    with pytest.raises(InputError, match="invalid embedding"):
        Vectors(engine, Invalid()).rebuild()
    assert original.search("saldo")[0].text == "saldo"


def test_duplicate_paths_and_empty_document_filter(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "alpha"))
    for name in ("a.md", "b.md"):
        (tmp_path / name).write_text("saldo", encoding="utf-8")
        engine.ingest(name)
    index = Vectors(engine, FixtureEncoder())
    assert index.rebuild() == 1
    docs = engine.documents()
    assert index.search("saldo")[0].reference.document.path == "a.md"
    assert index.search("saldo", document_id=docs[1].document_id)[0].reference.document.path == "b.md"
    assert index.search("saldo", document_id="missing") == []
