"""Retention (docs/observability-plan.md, section 4): spans are kept 30 days, but the model calls among them
are first summed into one row a day per model, so a year of spend outlives them. Scores are kept."""

import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .store import SCHEMA

SUMS = ("input", "output", "cache_read", "cache_write", "reasoning", "cost")
DAILY = """create table if not exists daily (day text, model text, calls integer, input integer, output integer,
    cache_read integer, cache_write integer, reasoning integer, cost real, primary key (day, model))"""
# a day cut in two by an earlier sweep is added to, never written over
ROLL = f"""insert into daily select substr(started, 1, 10), coalesce(model, ''), count(*),
    {", ".join(f"total({name})" for name in SUMS)} from model_calls where started < ? group by 1, 2
    on conflict do update set calls = calls + excluded.calls, {", ".join(f"{name} = {name} + excluded.{name}" for name in SUMS)}"""


def sweep(db_path: Path, days: int = 30) -> None:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat(timespec="milliseconds")
    db = sqlite3.connect(db_path)
    try:
        db.executescript(SCHEMA)
        db.execute(DAILY)
        with db:  # summed and deleted together, so a call is never counted twice nor lost
            db.execute(ROLL, (cutoff,))
            db.execute("delete from spans where started < ?", (cutoff,))
    finally:
        db.close()
