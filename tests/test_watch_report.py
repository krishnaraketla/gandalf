import json
import sqlite3
import calendar
from datetime import date, datetime, timedelta, timezone

import pytest
from starlette.testclient import TestClient

from gandalf import watch
from gandalf.customers import Customers
from gandalf.minds.scripted import ScriptedMind
from gandalf.watch.report import report
from gandalf.watch.store import SCHEMA
from gandalf.web.app import build

TURN = "a" * 32


def at(days=0.0, seconds=1) -> str:
    """A moment some days and seconds ago, written as the store writes it."""
    return (datetime.now(timezone.utc) - timedelta(days=days, seconds=seconds)).isoformat(timespec="milliseconds")


@pytest.fixture
def db(tmp_path):
    kept = sqlite3.connect(tmp_path / "telemetry.db")
    kept.executescript(SCHEMA)
    yield kept
    kept.close()


def put(db, name, ms=10, ok=1, trace=TURN, span="", parent=None, started=None, **attributes):
    db.execute("insert into spans values (?, ?, ?, ?, ?, ?, ?, ?)",
               (trace, span or f"{db.total_changes:016x}", parent, name, started or at(), ms, ok, json.dumps(attributes)))
    db.commit()


def model(db, cost, input=1000, output=100, started=None, trace=TURN, **more):
    put(db, "chat claude-opus-5-5", ms=400, parent="t1", started=started, trace=trace, **{
        "gen_ai.operation.name": "chat", "gen_ai.response.model": "claude-opus-5-5", "gen_ai.usage.input_tokens": input,
        "gen_ai.usage.output_tokens": output, "gen_ai.usage.cache_read.input_tokens": 600, "gandalf.cost.usd": cost, **more})


def cast(db, rune, ok=1, seconds=1, ms=50, span="", **more):
    put(db, f"execute_tool {rune}", ms=ms, ok=ok, span=span, parent="t1", started=at(seconds=seconds), **{
        "gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": rune, "gandalf.rune.chars": 300, **more})


def test_nothing_measured_is_an_empty_report_of_the_same_shape(tmp_path):
    empty = report(tmp_path, 20)
    days = calendar.monthrange(date.today().year, date.today().month)[1]
    assert empty["spend"] == {"today": 0, "week": 0, "month": 0, "budget": 20, "week_budget": 20 * 7 / days, "projected": 0}
    assert len(empty["daily"]) == 30 and empty["daily"][-1]["calls"] == 0
    assert empty["turns"]["count"] == 0 and empty["turns"]["p95"] is None
    assert empty["alerts"] == [] and empty["recent"] == [] and not (tmp_path / "telemetry.db").exists()


def test_spend_tokens_turns_and_their_time_split_are_summed(tmp_path, db):
    put(db, "invoke_agent gandalf", ms=2000, span="t1", **{
        "gen_ai.operation.name": "invoke_agent", "gen_ai.conversation.id": "c1", "gandalf.turn.outcome": "answered",
        "gandalf.turn.moves": 3, "gandalf.turn.repeats": 1})
    put(db, "invoke_agent gandalf", ms=500, ok=0, span="t2", trace="b" * 32, **{
        "gen_ai.operation.name": "invoke_agent", "gandalf.turn.outcome": "out_of_moves", "gandalf.turn.moves": 12})
    model(db, 0.5, started=at(seconds=2), **{"gandalf.context.used_ratio": 0.3, "gandalf.context.soul": 200, "gandalf.context.talk": 800})
    model(db, 0.25, **{"gandalf.context.used_ratio": 0.9, "gandalf.context.soul": 400})
    model(db, 9.0, started=at(days=40), trace="c" * 32)  # last month: in no total of this one
    cast(db, "files.write", ms=900, span="r1", **{"gandalf.rune.clipped": True})
    put(db, "approval", ms=700, parent="r1", **{"gandalf.approval.granted": True})  # the user's wait, inside the cast

    found = report(tmp_path, 20, {"c1": "Gardening"})
    assert found["spend"]["today"] == found["spend"]["week"] == found["spend"]["month"] == pytest.approx(0.75)
    assert found["daily"][-1] == {"day": datetime.now().date().isoformat(), "cost": 0.75, "input": 2000, "output": 200,
                                  "cache_read": 1200, "calls": 2}
    assert sum(day["calls"] for day in found["daily"]) == 2
    [opus] = found["models"]
    assert (opus["model"], opus["calls"], opus["input"], opus["cost"], opus["errors"]) == ("claude-opus-5-5", 2, 2000, 0.75, 0)
    turns = found["turns"]
    assert (turns["count"], turns["answered"], turns["out_of_moves"], turns["failed"], turns["repeats"]) == (2, 0.5, 1, 1, 1)
    assert turns["p95"] == 2000 and turns["moves"] == 7.5
    first = next(turn for turn in found["recent"] if turn["outcome"] == "answered")
    assert (first["model_ms"], first["rune_ms"], first["wait_ms"], first["cost"], first["tokens"]) == (800, 200, 700, 0.75, 2200)
    assert found["runes"] == [{"rune": "files.write", "calls": 1, "failures": 0, "ms": 900, "slowest": 900, "chars": 300, "clipped": 1}]
    assert found["context"]["chats"][0] == {"chat": "c1", "title": "Gardening", "used": 0.9, "at": found["context"]["chats"][0]["at"]}
    assert {part["part"]: part["tokens"] for part in found["context"]["parts"]} == {"soul": 300, "talk": 800}
    assert found["approvals"] == {"asked": 1, "granted": 1, "wait": 700}
    assert found["alerts"] == [{"kind": "context", "text": "Gardening is 90% full."}]


def test_alerts_for_the_budget_a_failing_rune_and_a_failed_fire(tmp_path, db):
    model(db, 25.0)
    for seconds in (3, 2, 1):
        cast(db, "mail.send", ok=0, seconds=seconds)
    cast(db, "files.read", ok=0, seconds=5)
    cast(db, "files.read", seconds=4)  # failed once, then worked: no alert
    put(db, "fire morning", ms=90, ok=0, **{"gandalf.fire.name": "morning", "gandalf.fire.late_s": 4})
    put(db, "thread.connect mail", ms=30)
    put(db, "GET /chats", ms=5, ok=0)
    put(db, "GET /fires", ms=15)
    db.execute("insert into scores values ('t', 'c1', 1, ''), ('u', 'c1', -1, ''), ('v', 'c1', 1, '')")
    db.commit()

    found = report(tmp_path, 20)
    assert [alert["kind"] for alert in found["alerts"]] == ["budget", "rune", "fire"]
    assert "mail.send" in found["alerts"][1]["text"] and "morning" in found["alerts"][2]["text"]
    assert found["fires"][0] | {"last": ""} == {"fire": "morning", "count": 1, "failures": 1, "ms": 90, "late_s": 4, "last": "", "last_ok": 0}
    other = {row["kind"]: row for row in found["other"]}
    assert set(other) == {"thread.connect", "GET /chats", "GET /fires"}  # a web request keeps its route
    assert (other["GET /chats"]["failures"], other["GET /fires"]["slowest"]) == (1, 15)
    assert found["thumbs"] == {"up": 2, "down": 1}


def test_real_spans_land_in_the_report(tmp_path):
    watch.start(tmp_path)
    token = watch.here.set(tmp_path)
    try:
        with watch.span("invoke_agent gandalf", **{"gen_ai.operation.name": "invoke_agent", "gandalf.turn.outcome": "answered"}):
            with watch.span("approval", **{"gandalf.approval.granted": False}):
                pass
    finally:
        watch.here.reset(token)
        watch.stop()
    found = report(tmp_path, 20)
    assert found["turns"]["count"] == 1 and found["approvals"]["asked"] == 1 and found["approvals"]["granted"] == 0
    assert found["recent"][0]["wait_ms"] > 0


def test_the_watch_page_is_served_only_to_its_seat(home, monkeypatch, db):
    monkeypatch.setenv("GANDALF_BUDGET", "5")
    model(db, 6.0)
    with TestClient(build(home, ScriptedMind), base_url="http://127.0.0.1") as client:
        page = client.get("/watch").json()
        assert page["spend"]["budget"] == 5 and page["alerts"][0]["kind"] == "budget" and isinstance(page["process"], dict)
        Customers(home).key("ana")  # once there are customers, the door wants a key
        assert client.get("/watch").status_code == 403
