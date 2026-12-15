"""The Chronicle: Gandalf's memory, kept as scrolls he writes and rereads in every conversation.
The user scroll holds lasting facts about the user; other scrolls are named for what they keep.
A fact written after he read outside content is marked unconfirmed until the user confirms it."""

import re
from datetime import date
from pathlib import Path

from .names import PLAIN

USER = "user"
DOUBT = " (unconfirmed: came after outside content)"


class Chronicle:
    def __init__(self, root: Path):
        self.root = Path(root)

    def write(self, note: str, scroll: str = USER, unconfirmed: bool = False) -> None:
        with self._scroll(scroll, made=True).open("a") as kept:
            kept.write(f"- {date.today()}{DOUBT if unconfirmed else ''}: {' '.join(note.split())}\n")

    def scrolls(self) -> dict[str, str]:
        """Every scroll by name, the user scroll first."""
        files = sorted(self.root.glob("*.md"), key=lambda file: (file.stem != USER, file.stem))
        return {file.stem: file.read_text() for file in files}

    def read(self) -> str:
        return "\n".join(f"Scroll {name}:\n{text}" for name, text in self.scrolls().items())

    def search(self, words: str) -> list[str]:
        return [f"{name}: {line}" for name, text in self.scrolls().items()
                for line in text.splitlines() if words.lower() in line.lower()]

    def forget(self, scroll: str, words: str) -> int:
        """Removes every line of the scroll holding the words. Returns how many."""
        return self._rewrite(scroll, words, lambda line: None)

    def confirm(self, scroll: str, words: str) -> int:
        return self._rewrite(scroll, words, lambda line: line.replace(DOUBT, ""))

    def _rewrite(self, scroll: str, words: str, change) -> int:
        file, kept, changed = self._scroll(scroll), [], 0
        for line in file.read_text().splitlines():
            if words and words.lower() in line.lower():
                changed += 1
                line = change(line)
            if line is not None:
                kept.append(line)
        file.write_text("".join(f"{line}\n" for line in kept))
        return changed

    def _scroll(self, name: str, made: bool = False) -> Path:
        if not re.fullmatch(PLAIN, name):
            raise ValueError(f"a scroll's name is a plain word such as user or garden, not {name!r}")
        if made:
            self.root.mkdir(parents=True, exist_ok=True)
        elif not (self.root / f"{name}.md").exists():
            raise ValueError(f"there is no scroll named {name}")
        return self.root / f"{name}.md"
