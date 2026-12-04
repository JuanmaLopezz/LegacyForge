import os
from pathlib import Path

import pytest

from legacyforge.knowledge import Knowledge
from legacyforge.vectors import Encoder, Vectors
from legacyforge.workspace import InputError, Workspace

pytest.importorskip("chromadb")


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
