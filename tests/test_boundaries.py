import os
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from legacyforge.knowledge import Knowledge
from legacyforge.workspace import InputError, Workspace


def test_directory_link_and_office_limits(tmp_path):
    root = tmp_path / "project"
    root.mkdir()
    engine = Knowledge(Workspace(root, "demo"))
    outside = tmp_path / "private"
    outside.mkdir()
    (outside / "example.md").write_text("Synthetic restricted note", encoding="utf-8")
    alias = root / "alias"
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(outside), str(alias))
    else:
        alias.symlink_to(outside, target_is_directory=True)
    with pytest.raises(InputError):
        engine.ingest("alias/example.md")
    with ZipFile(root / "manual.docx", "w", ZIP_DEFLATED) as z:
        for i in range(2001):
            z.writestr(str(i), "")
    with pytest.raises(InputError):
        engine.ingest("manual.docx")
    assert engine.documents() == []


def test_ebcdic_and_typed_decode_failure(tmp_path):
    engine = Knowledge(Workspace(tmp_path, "project"))
    (tmp_path / "member.cbl").write_bytes("Saldo sintético".encode("cp037"))
    engine.ingest("member.cbl", "cp037")
    assert engine.search("saldo")[0].reference.document.encoding == "cp037"
