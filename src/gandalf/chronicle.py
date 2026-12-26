"""The Chronicle: Gandalf's memory, kept as scrolls he writes and rereads in every conversation.
Every home starts with two standard scrolls, empty: user holds lasting facts about the user; today holds what is on
the user's mind today, and is cleared once the day is over. Other scrolls are named for what they keep. Events are not
kept here: they are on the Horizon.
A fact written after he read outside content is marked unconfirmed until the user confirms it."""

import re
from datetime import date
from pathlib import Path

from .names import PLAIN

USER, TODAY = "user", "today"
STANDARD = (USER, TODAY)  # every home has these, empty until written
DOUBT = " (unconfirmed: came after outside content)"
DATED_LINE = re.compile(r"- (\d{4}-\d{2}-\d{2})( \(unconfirmed[^)]*\))?: (.*)")


class Chronicle:
    def __init__(self, root: Path):
        self.root = Path(root)

    def write(self, note: str, scroll: str = USER, unconfirmed: bool = False) -> None:
        self._prune(scroll)
        with self._scroll(scroll, made=True).open("a") as kept:
            kept.write(f"- {date.today()}{DOUBT if unconfirmed else ''}: {' '.join(note.split())}\n")

    def scrolls(self) -> dict[str, str]:
        """Every scroll by name, the user scroll first, the standard ones even when still empty."""
        names = {file.stem for file in self.root.glob("*.md")} | set(STANDARD)
        found = {name: self._read(name) for name in names}
        return {name: found[name] for name in sorted(found, key=lambda name: (name != USER, name))}

    def read(self) -> str:
        return "\n".join(f"Scroll {name}:\n{text or '(nothing yet)'}" for name, text in self.scrolls().items())

    def _read(self, name: str) -> str:
        file = self.root / f"{name}.md"
        text = file.read_text() if file.exists() else ""
        return self._fresh(name, text)

    def _prune(self, name: str) -> None:
        """Drops the earlier days' notes from today, as the file is written."""
        file = self.root / f"{name}.md"
        if name == TODAY and file.exists():
            file.write_text(self._fresh(name, file.read_text()))

    @staticmethod
    def _fresh(name: str, text: str) -> str:
        """The notes still in date: today keeps only today's. A line with no date in it is kept as it is."""
        if name != TODAY:
            return text
        return "".join(line for line in text.splitlines(keepends=True)
                       if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", line[2:12]) or line[2:12] == str(date.today()))

    def replace(self, scroll: str, notes: list[str]) -> int:
        """Replaces every note of a scroll with these lines, each a note as recall shows it (YYYY-MM-DD: text). A line with
        no day gets today's. Returns how many notes."""
        kept = []
        for line in notes:
            line = " ".join(line.split()).removeprefix("- ")
            if not line:
                continue
            found = DATED_LINE.fullmatch(f"- {line}")
            if found:
                day, doubt, text = found.groups()
            else:
                day, doubt, text = str(date.today()), "", line
            kept.append(f"- {day}{doubt or ''}: {text}\n")
        self._scroll(scroll, made=True).write_text("".join(kept))
        return len(kept)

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
