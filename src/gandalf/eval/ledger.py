"""The append-only ledger of eval trials. A rerun is a new run id. Nothing is overwritten."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

COLUMNS = (
    "run_id", "task", "trial", "family", "weight", "mind", "model", "harness",
    "git", "prompt_hash", "price_date", "cap", "trace", "status",
    "passed", "checklist", "mines", "casts", "repeats", "unknown",
    "input", "output", "cache_read", "cache_write", "reasoning",
    "dollars", "title_dollars", "priced", "model_ms", "rune_ms", "other_ms",
    "used_ratio", "parts", "started",
)

SCHEMA = f"""
create table if not exists trials (
    {", ".join(f"{name} {'real' if name in {'weight', 'checklist', 'dollars', 'title_dollars', 'model_ms', 'rune_ms', 'other_ms', 'used_ratio'} else 'integer' if name in {'trial', 'passed', 'mines', 'casts', 'repeats', 'unknown', 'input', 'output', 'cache_read', 'cache_write', 'reasoning', 'priced', 'cap'} else 'text'}" for name in COLUMNS)},
    primary key (run_id, task, trial))
"""


def open_ledger(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add(path: Path, row: dict) -> None:
    """One trial. A second insert of the same run, task and trial is refused."""
    db = open_ledger(path)
    try:
        row = {"started": datetime.now(timezone.utc).isoformat(timespec="seconds"), **row}
        with db:
            db.execute(
                f"insert into trials ({', '.join(COLUMNS)}) values ({', '.join('?' for _ in COLUMNS)})",
                [row.get(name) for name in COLUMNS],
            )
    finally:
        db.close()


def rows(path: Path) -> list[dict]:
    if not path.exists():
        return []
    db = open_ledger(path)
    try:
        return [dict(row) for row in db.execute("select * from trials order by started, task, trial")]
    finally:
        db.close()
