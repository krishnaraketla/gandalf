"""The Watch page's numbers: plain SQL over a home's telemetry.db, summed for a person to read.

Only counts, timings, tokens, dollars and names: the store keeps no words, so none can show here."""

import calendar
import math
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from .store import SCHEMA

DAYS = 30     # the daily chart, and the window of the tables
RECENT = 15   # turns in the waterfall
FULL = 0.8    # a chat whose context is fuller than this is an alert
OWN = ("chat", "invoke_agent", "execute_tool", "approval", "fire")  # span kinds with a table of their own
MONTH = "strftime('%Y-%m', started, 'localtime') = strftime('%Y-%m', 'now', 'localtime')"
RATIO = "json_extract(attributes, '$.\"gandalf.context.used_ratio\"')"


def report(home_root: Path, budget: float, titles: dict[str, str] | None = None) -> dict:
    """titles: each chat's name by its id, so a full chat is named rather than numbered."""
    db = opened(Path(home_root) / "telemetry.db")
    since = (datetime.now(timezone.utc) - timedelta(days=DAYS)).isoformat(timespec="milliseconds")
    try:
        chats = [{**chat, "title": (titles or {}).get(chat["chat"]) or "A chat"} for chat in rows(db, f"""
            select turns.chat, {RATIO} as used, max(spans.started) as at from spans join turns using (trace)
            where {RATIO} is not null and turns.chat != '' group by turns.chat order by used desc""")]
        found = {
            "spend": spend(db, budget), "daily": daily(db), "models": rows(db, f"""
                select model, count(*) as calls, total(input) as input, total(output) as output, total(cache_read) as cache_read,
                       total(cache_write) as cache_write, total(reasoning) as reasoning, total(cost) as cost,
                       avg(ms) as ms, sum(ok = 0) as errors
                from model_calls where {MONTH} group by model order by cost desc"""),
            "turns": turns(db, since), "recent": rows(db, """
                select started, ms, ok, outcome, moves, spell,
                       (select total(cost) from model_calls where trace = turns.trace) as cost,
                       (select total(input) + total(output) from model_calls where trace = turns.trace) as tokens,
                       (select total(ms) from model_calls where trace = turns.trace) as model_ms,
                       (select total(ms) from rune_casts where trace = turns.trace) - (select total(ms) from spans
                           where trace = turns.trace and name = 'approval' and parent in (select span from rune_casts where trace = turns.trace))
                           as rune_ms,  -- a write's cast waits for the user inside it; that wait is counted once, as waiting
                       (select total(ms) from spans where trace = turns.trace and name = 'approval') as wait_ms
                from turns order by started desc limit ?""", RECENT),
            "runes": rows(db, """
                select rune, count(*) as calls, sum(ok = 0) as failures, avg(ms) as ms, max(ms) as slowest,
                       avg(chars) as chars, total(clipped) as clipped
                from rune_casts where started >= ? group by rune order by calls desc""", since),
            "context": {"chats": chats[:10], "parts": rows(db, """
                select substr(key, 17) as part, avg(value) as tokens
                from (select attributes from spans where name like 'chat %' order by started desc limit 50), json_each(attributes)
                where key like 'gandalf.context.%' and key != 'gandalf.context.used_ratio' group by part order by tokens desc""")},
            "approvals": one(db, """
                select count(*) as asked, total(json_extract(attributes, '$."gandalf.approval.granted"')) as granted, avg(ms) as wait
                from spans where name = 'approval' and started >= ?""", since),
            "thumbs": one(db, "select total(score > 0) as up, total(score < 0) as down from scores"),
            "other": rows(db, f"""
                select kind, count(*) as count, sum(ok = 0) as failures, avg(ms) as ms, max(ms) as slowest
                from (select case when name glob '[A-Z]* /*' then name  -- a web request keeps its route
                      else substr(name, 1, instr(name || ' ', ' ') - 1) end as kind, ok, ms from spans where started >= ?)
                where kind not in ({", ".join("?" * len(OWN))}) group by kind order by count desc""", since, *OWN),
            "fires": rows(db, """
                select coalesce(json_extract(attributes, '$."gandalf.fire.name"'), substr(name, 6)) as fire, count(*) as count,
                       sum(ok = 0) as failures, avg(ms) as ms, avg(json_extract(attributes, '$."gandalf.fire.late_s"')) as late_s,
                       max(started) as last, ok as last_ok
                from spans where name like 'fire %' and started >= ? group by fire order by last desc""", since),
        }
        found["alerts"] = alerts(found, chats, [rune for (rune,) in db.execute("""
            select rune from (select rune, ok, row_number() over (partition by rune order by started desc) as nth from rune_casts)
            where nth <= 3 group by rune having count(*) = 3 and sum(ok) = 0""")])
        return found
    finally:
        db.close()


def opened(path: Path) -> sqlite3.Connection:
    """An empty store in memory when nothing was measured yet, so every query still answers, with nothing."""
    db = sqlite3.connect(path if path.exists() else ":memory:")
    db.row_factory = sqlite3.Row
    if not path.exists():
        db.executescript(SCHEMA)
    return db


def rows(db, sql: str, *args) -> list[dict]:
    return [dict(row) for row in db.execute(sql, args)]


def one(db, sql: str, *args) -> dict:
    return rows(db, sql, *args)[0]


def spend(db, budget: float) -> dict:
    today, week, month = db.execute(f"""select
        total(case when date(started, 'localtime') = date('now', 'localtime') then cost end),
        total(case when date(started, 'localtime') > date('now', 'localtime', '-7 days') then cost end),
        total(case when {MONTH} then cost end) from model_calls""").fetchone()
    now = date.today()
    days = calendar.monthrange(now.year, now.month)[1]
    return {"today": today, "week": week, "month": month, "budget": budget, "week_budget": budget * 7 / days,
            "projected": month / now.day * days}


def daily(db) -> list[dict]:
    """Every one of the last DAYS days, a quiet one as zeros, so the chart has no gaps."""
    kept = {row["day"]: row for row in rows(db, """
        select date(started, 'localtime') as day, total(cost) as cost, total(input) as input, total(output) as output,
               total(cache_read) as cache_read, count(*) as calls
        from model_calls where date(started, 'localtime') > date('now', 'localtime', ?) group by day""", f"-{DAYS} days")}
    days = [(date.today() - timedelta(days=back)).isoformat() for back in reversed(range(DAYS))]
    return [kept.get(day, {"day": day, "cost": 0, "input": 0, "output": 0, "cache_read": 0, "calls": 0}) for day in days]


def turns(db, since: str) -> dict:
    found = one(db, """
        select count(*) as count, avg(outcome = 'answered') as answered, total(outcome = 'out_of_moves') as out_of_moves,
               total(ok = 0) as failed, avg(ms) as ms, avg(moves) as moves, total(repeats) as repeats, total(rejected) as rejected
        from turns where started >= ?""", since)
    times = [ms for (ms,) in db.execute("select ms from turns where started >= ? order by ms", (since,))]
    return {**found, "p95": times[math.ceil(len(times) * 0.95) - 1] if times else None}


def alerts(found: dict, chats: list[dict], failing: list[str]) -> list[dict]:
    spend, said = found["spend"], []
    if spend["budget"] and spend["month"] > spend["budget"]:
        said.append({"kind": "budget", "text": f"This month's spend, ${spend['month']:.2f}, is past the ${spend['budget']:.2f} budget."})
    elif spend["budget"] and spend["projected"] > spend["budget"]:
        said.append({"kind": "budget", "text": f"This month is on course for ${spend['projected']:.2f}, past the ${spend['budget']:.2f} budget."})
    said += [{"kind": "context", "text": f"{chat['title']} is {chat['used']:.0%} full."} for chat in chats if chat["used"] > FULL]
    said += [{"kind": "rune", "text": f"{rune} failed its last 3 casts."} for rune in failing]
    said += [{"kind": "fire", "text": f"Signal Fire {fire['fire']} failed when it was last lit."} for fire in found["fires"] if not fire["last_ok"]]
    return said
