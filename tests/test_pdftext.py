"""PDF text for eval checkers: clear streams and Chromium/Skia output."""

from pathlib import Path

import pytest

from gandalf.eval.pdftext import pdf_text


def test_hand_built_clear_stream(tmp_path):
    path = tmp_path / "note.pdf"
    path.write_bytes(b"%PDF-1.1\nstream\nDune is due Friday\nendstream\n%%EOF")
    text = pdf_text(path)
    assert "Dune" in text and "Friday" in text


def test_chromium_docs_pdf_from_eval_run():
    path = Path("evals/runs/full-paste-openai-20261217T214837/0-docs-pdf/workspace/note.pdf")
    if not path.is_file():
        pytest.skip("eval run artifact not present")
    text = pdf_text(path)
    assert "Dune" in text and "Friday" in text


def test_missing_file(tmp_path):
    assert pdf_text(tmp_path / "nope.pdf") == ""
