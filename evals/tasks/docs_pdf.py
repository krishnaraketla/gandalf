"""Make a PDF that contains the lines that were asked for."""

from gandalf.eval.pdftext import pdf_text
from gandalf.eval.task import Task, World, verdict


def check(world: World):
    text = pdf_text(world.home.workspace / "note.pdf")
    ok = "Dune" in text and "Friday" in text
    return verdict(ok, 1.0 if ok else 0.0)


def write(home, words: str):
    home.workspace.mkdir(parents=True, exist_ok=True)
    (home.workspace / "note.pdf").write_bytes(f"%PDF-1.1\nstream\n{words}\nendstream\n%%EOF".encode())
    return World(home, answer="The PDF is written.")


def success(home):
    return write(home, "Dune is due Friday")


def miss(home):
    return write(home, "Nothing to report")


TASK = Task(
    id="docs.pdf", family="files", order=19, weight=0,
    said="Make a PDF named note.pdf whose text says that Dune is due Friday.",
    check=check, success=success, miss=miss,
)
