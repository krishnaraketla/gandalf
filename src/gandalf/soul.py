"""Gandalf's soul: who he is. It starts as the soul.md beside his prompt; each home keeps its own
copy, which grows as Gandalf learns who he is with that person."""

from datetime import date
from pathlib import Path

SEED = Path(__file__).parent / "agent" / "soul.md"


class Soul:
    def __init__(self, path: Path):
        self.path = Path(path)

    def read(self) -> str:
        return (self.path if self.path.exists() else SEED).read_text()

    def grow(self, line: str) -> None:
        """Adds one line under "Who I am becoming". What came before is kept as it was."""
        if not self.path.exists():
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(SEED.read_text())
        with self.path.open("a") as soul:
            soul.write(f"- {date.today()}: {' '.join(line.split())}\n")
