"""Brings in the events an older home kept as notes in its Chronicle. The scrolls are set aside, not deleted."""

import re
from pathlib import Path

from .event import DAY
from .store import Horizon

NOTE = re.compile(rf"- ({DAY})( \(unconfirmed[^)]*\))?: (.*?)( \(done\))?")


def adopt(horizon: Horizon, scrolls: Path) -> None:
    for file in filter(Path.exists, (scrolls / "soon.md", scrolls / "ahead.md")):
        for note in filter(None, map(NOTE.fullmatch, file.read_text().splitlines())):
            day, doubt, title, done = note.groups()
            horizon.add(title=title, start=day, unconfirmed=bool(doubt), done=[day] if done else [])
        file.rename(file.with_suffix(".moved"))
