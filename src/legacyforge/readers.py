"""Bounded local readers with one-based source locations."""

import csv
import io
import re
import zipfile
from collections.abc import Iterator
from pathlib import Path

from defusedxml.ElementTree import fromstring
from openpyxl import load_workbook
from pypdf import PdfReader

from .contracts import Location
from .workspace import InputError

TEXT = {
    ".txt",
    ".md",
    ".json",
    ".yaml",
    ".yml",
    ".cbl",
    ".cob",
    ".cobol",
    ".cpy",
    ".copy",
    ".cl",
    ".clle",
    ".clp",
    ".sql",
    ".dds",
    ".pf",
    ".lf",
    ".dspf",
    ".rpg",
    ".rpgle",
    ".sqlrpgle",
    ".log",
    ".sqlcbl",
    ".sqlcblle",
    ".cblle",
}
SUPPORTED = TEXT | {".pdf", ".docx", ".xlsx", ".csv"}
CHUNK_SIZE = 1200
MAX_UNITS = 100_000
SECRET = re.compile(
    r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\b(?:ghp_|sk-ant-)[\w-]{25,}"
)


def office_archive(data: bytes) -> zipfile.ZipFile:
    archive = zipfile.ZipFile(io.BytesIO(data))
    members = archive.infolist()
    if (
        len(members) > 2000
        or sum(m.file_size for m in members) > 32 * 1024**2
        or any(m.flag_bits & 1 for m in members)
    ):
        archive.close()
        raise InputError("archive exceeds limits or is encrypted")
    return archive


def units(ext: str, data: bytes, encoding: str):
    if ext in TEXT | {".csv"}:
        if encoding not in {"utf-8-sig", "cp037", "cp500", "cp1140", "latin-1"}:
            raise InputError("unsupported text encoding")
        text = data.decode(encoding)
        if "\x00" in text:
            raise InputError("binary text input")
        if ext == ".csv":
            for n, row in enumerate(csv.reader(io.StringIO(text, newline=""), strict=True), 1):
                yield "row", n, None, " | ".join(row)
        else:
            for n, line in enumerate(text.splitlines(), 1):
                yield "line", n, None, line
    elif ext == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise InputError("invalid PDF header")
        reader = PdfReader(io.BytesIO(data), strict=True)
        if reader.is_encrypted or len(reader.pages) > 500:
            raise InputError("encrypted or oversized PDF")
        for n, page in enumerate(reader.pages, 1):
            yield "page", n, None, page.extract_text() or ""
    elif ext == ".docx":
        with office_archive(data) as archive:
            root = fromstring(archive.read("word/document.xml"))
            ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
            for n, p in enumerate(root.iter(ns + "p"), 1):
                yield "paragraph", n, None, "".join(t.text or "" for t in p.iter(ns + "t"))
    elif ext == ".xlsx":
        with office_archive(data):
            book = load_workbook(io.BytesIO(data), read_only=True, data_only=True, keep_links=False)
            try:
                for sheet in book.worksheets:
                    if (sheet.max_column or 0) > 256 or (sheet.max_row or 0) > MAX_UNITS:
                        raise InputError("worksheet exceeds limits")
                    for n, row in enumerate(sheet.iter_rows(values_only=True), 1):
                        if len(row) > 256:
                            raise InputError("worksheet exceeds column limit")
                        yield (
                            "row",
                            n,
                            sheet.title,
                            " | ".join(str(x) for x in row if x is not None),
                        )
            finally:
                book.close()
    else:
        raise InputError("unsupported document format")


def chunks(name: str, data: bytes, encoding: str) -> Iterator[tuple[Location, str]]:
    ext = Path(name).suffix.lower()
    block = []
    start = end = length = total = 0
    last = ("line", None)
    for count, (unit, n, sheet, value) in enumerate(units(ext, data, encoding), 1):
        total += len(value)
        if count > MAX_UNITS or total > 8 * 1024**2 or SECRET.search(value):
            raise InputError("source exceeds limits or contains excluded material")
        if block and (
            (unit, sheet) != last
            or length + len(value) + 1 > CHUNK_SIZE
            or unit != "line"
            or not value.strip()
        ):
            yield Location(unit=last[0], sheet=last[1], start=start, end=end), "\n".join(block)
            block, length = [], 0
        if not value.strip():
            continue
        last = unit, sheet
        while len(value) > CHUNK_SIZE:
            yield Location(unit=unit, sheet=sheet, start=n, end=n), value[:CHUNK_SIZE]
            value = value[CHUNK_SIZE:]
        if not block:
            start = n
        block.append(value)
        end = n
        length += len(value) + 1
    if block:
        yield Location(unit=last[0], sheet=last[1], start=start, end=end), "\n".join(block)
