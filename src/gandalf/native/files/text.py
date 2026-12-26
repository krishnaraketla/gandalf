"""The words in a file, whatever kind it is."""

import re
from html import unescape
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from openpyxl import load_workbook
from pptx import Presentation
from pypdf import PdfReader
from pypdf.errors import PyPdfError


def pdf(file: Path) -> str:
    return "\n\n".join(page.extract_text() for page in PdfReader(file).pages)


def word(file: Path) -> str:
    with ZipFile(file) as inside:
        page = inside.read("word/document.xml").decode()
    return unescape(re.sub(r"<[^>]+>", "", re.sub(r"</w:p>|<w:br/>", "\n", page).replace("<w:tab/>", "\t")))


def sheet(file: Path) -> str:
    book = load_workbook(file, read_only=True, data_only=True)
    return "\n\n".join(f"## {page.title}\n" + "\n".join(",".join("" if cell is None else str(cell) for cell in row) for row in page.values) for page in book)


def deck(file: Path) -> str:
    slides = enumerate(Presentation(file).slides, 1)
    return "\n\n".join(f"## Slide {number}\n" + "\n".join(shape.text_frame.text for shape in slide.shapes if shape.has_text_frame) for number, slide in slides)


KINDS = {".pdf": pdf, ".docx": word, ".xlsx": sheet, ".pptx": deck}


def text(file: Path) -> str:
    """The file's words. One that has none, such as a picture, is a ValueError."""
    try:
        said = KINDS[file.suffix.lower()](file) if file.suffix.lower() in KINDS else file.read_text(errors="replace")
    except (BadZipFile, KeyError, PyPdfError):
        raise ValueError(f"{file.name} is damaged or locked, and cannot be read") from None
    if "\0" in said or not said.strip() and file.stat().st_size:
        raise ValueError(f"{file.name} has no text to read: it may be a picture, a scan, a sound or an app's own file")
    return said
