"""The words inside a PDF, enough to check that a document contains what was asked for.

Hand-built PDFs often leave the words in a clear stream; Chromium/Skia PDFs (from
`documents.pdf`) usually do not — glyphs + ToUnicode, not plain ASCII. Prefer
`pdftotext` when it is on PATH; fall back to raw/zlib scraping so simple fixtures
still work without Poppler."""

import re
import shutil
import subprocess
import zlib
from pathlib import Path


def pdf_text(path: Path) -> str:
    if not path.is_file() or path.read_bytes()[:5] != b"%PDF-":
        return ""
    if extracted := _pdftotext(path):
        return extracted
    return _scrape(path)


def _pdftotext(path: Path) -> str:
    if not shutil.which("pdftotext"):
        return ""
    try:
        reply = subprocess.run(
            ["pdftotext", "-layout", str(path), "-"],
            capture_output=True, text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return reply.stdout if reply.returncode == 0 else ""


def _scrape(path: Path) -> str:
    """Uncompressed streams and the raw file — enough for a hand-built PDF with the words in the clear."""
    data = path.read_bytes()
    pieces = [data.decode("latin1", errors="ignore")]
    for blob in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            blob = zlib.decompress(blob)
        except zlib.error:
            pass
        pieces.append(blob.decode("latin1", errors="ignore"))
    return "\n".join(pieces)
