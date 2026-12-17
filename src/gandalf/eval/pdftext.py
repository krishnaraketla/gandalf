"""The words inside a PDF, enough to check that a document contains what was asked for.

Playwright often compresses the page stream. Uncompressed streams, and the raw file, are read too,
so a hand-built PDF with the words in the clear still counts."""

import re
import zlib
from pathlib import Path


def pdf_text(path: Path) -> str:
    if not path.is_file() or not path.read_bytes()[:5] == b"%PDF-":
        return ""
    data = path.read_bytes()
    pieces = [data.decode("latin1", errors="ignore")]
    for blob in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            blob = zlib.decompress(blob)
        except zlib.error:
            pass
        pieces.append(blob.decode("latin1", errors="ignore"))
    return "\n".join(pieces)
