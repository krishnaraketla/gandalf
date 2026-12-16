"""The Seeing-stone Record: an append-only log of everything Gandalf does."""

import json
from datetime import datetime, timezone
from pathlib import Path

from . import watch


class Record:
    def __init__(self, path: Path):
        self.path = Path(path)

    def note(self, event: str, **details) -> None:
        entry = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": event, **details}
        if trace := watch.trace_id():  # the trace this happened in, so the entry opens its timings
            entry["trace"] = trace
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as log:
            log.write(json.dumps(entry, default=str) + "\n")

    def entries(self, event: str | None = None) -> list[dict]:
        if not self.path.exists():
            return []
        entries = [json.loads(line) for line in self.path.read_text().splitlines()]
        return [entry for entry in entries if event in (None, entry["event"])]
