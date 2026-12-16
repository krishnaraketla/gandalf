"""The user's thumbs on an answer, kept beside the spans of the turn that gave it."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .store import SCHEMA


def rate(home_root: Path, trace: str, chat: str, score: int) -> None:
    """score: 1 up, -1 down, 0 to take the thumb back."""
    db = sqlite3.connect(Path(home_root) / "telemetry.db")
    try:
        db.executescript(SCHEMA)  # the first rating may come before any span was kept
        with db:
            if score:
                at = datetime.now(timezone.utc).isoformat(timespec="seconds")
                db.execute("insert or replace into scores values (?, ?, ?, ?)", (trace, chat, score, at))
            else:
                db.execute("delete from scores where trace = ?", (trace,))
    finally:
        db.close()
