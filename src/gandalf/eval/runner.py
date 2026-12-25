"""Run the suite. One trial is a sweep. The ceiling stops the next task, never the one already started.

Cost comes from the home's telemetry. A scripted mind records no model call, so a scripted run
costs nothing. A model with no verified price is not stopped at the ceiling: the report says so,
and the provider balance is the only limit."""

import json
import os
import secrets
import sqlite3
import sys
from collections.abc import Callable
from contextlib import AsyncExitStack, nullcontext
from datetime import datetime, timezone
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))  # fixture worlds live in tests/, next to the package

from mcp import Client

from ..agent.gandalf import Gandalf
from ..agent.threads import open_threads
from ..gate import Doorkeeper, FixedGate
from ..home import Home
from ..minds.scripted import ScriptedMind
from ..strongbox import HOUSE_KEYS, MemoryStrongbox, Strongbox
from .. import watch
from ..watch import store
from ..watch.stamp import facts
from . import ledger
from .task import Env, Task, Verdict, World
from tests.fixture.calendar.server import build as calendar
from tests.fixture.contacts.server import build as contacts
from tests.fixture.mailbox.server import build as mailbox

CEILING = 5.0
APPS = {"mailbox": mailbox, "calendar": calendar, "contacts": contacts}


def eval_strongbox() -> MemoryStrongbox:
    """One trial's vault. Empty except for house web-search keys from this install's keychain."""
    box = MemoryStrongbox()
    try:
        house = Strongbox().house
    except Exception:
        return box
    for app, name in HOUSE_KEYS:
        if value := house.get(app, name):
            box.house.put(app, name, value)
    return box


def wire(move: dict) -> str:
    """A move as a mind answers it."""
    move = dict(move)
    steps = str(move.pop("next_steps", "") or "")
    if "cast" in move:
        move = {"cast": move["cast"], "inputs": [{"name": name, "value": str(value)} for name, value in move["inputs"].items()]}
    return json.dumps({"move": move, "next_steps": steps})


async def sweep(root, ledger_path, tasks: list[Task], *, provider: str, model: str, harness: str,
                trials: int = 1, ceiling: float = CEILING, mind_for: Callable | None = None, scripted: bool = False) -> str:
    """Runs every task, up to `trials` times, and appends one ledger row each. Returns the run id."""
    run_id = f"{harness}-{provider}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}"
    previous = {name: os.environ.get(name) for name in ("GANDALF_HARNESS", "GANDALF_MIND", "GANDALF_MODEL")}
    os.environ["GANDALF_HARNESS"] = harness
    if not scripted:
        os.environ["GANDALF_MIND"] = provider
        os.environ["GANDALF_MODEL"] = model
    spent, can_stop = 0.0, True
    seal = secrets.token_hex(4)  # one session for the sweep: each task keeps its own home, and they share this code
    dropping = store.drop_content
    store.drop_content = False  # evals keep prompts, replies, rune inputs and results
    try:
        for trial in range(trials):
            for task in tasks:
                if can_stop and spent >= ceiling:
                    ledger.add(ledger_path, blank(run_id, task, trial, provider, model, harness, "not_run"))
                    continue
                home = Home(root / run_id / f"{trial}-{task.id.replace('.', '-')}", eval_strongbox())
                row = await one(task, home, trial, run_id, provider, model, harness, mind_for, scripted, seal)
                ledger.add(ledger_path, row)
                if row["dollars"] is None:
                    can_stop = False
                else:
                    spent += row["dollars"]
    finally:
        store.drop_content = dropping
        for name, value in previous.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    return run_id


async def one(task: Task, home: Home, trial: int, run_id: str, provider: str, model: str, harness: str,
              mind_for: Callable | None, scripted: bool, seal: str = "") -> dict:
    if task.prepare:
        task.prepare(home)
    door = Doorkeeper(FixedGate(True))
    world = World(home=home)
    token = watch.here.set(home.root)  # this task's spans belong to its own home, not whoever started the tracer
    try:
        async with open_threads(home, door) as (threads, sessions, _):
            env = Env(home, door, threads, sessions, world, seal=seal)
            stage = task.stage(home) if task.stage else nullcontext({})
            with stage as extras:
                env.extras = dict(extras or {})
                world.url = env.extras.get("url", "")
                async with AsyncExitStack() as stack:
                    clients = {}
                    for name in task.attached():
                        clients[name] = await stack.enter_async_context(Client(APPS[name]()))
                        threads[name] = clients[name]
                    try:
                        await act(task, env, mind_for, scripted)
                        await observe_apps(world, clients)
                    finally:
                        for name in clients:
                            threads.pop(name, None)
                if task.observe:
                    task.observe(world)
        measured = usage(home)
        if task.run:
            world.woke = measured["turns"] > 0  # a quiet watch that never starts a turn stays asleep
        verdict = task.check(world)
    except Exception as problem:
        world.answer = f"{type(problem).__name__}: {problem}"
        verdict = Verdict(False, 0.0, 0)
        measured = usage(home)
    finally:
        watch.here.reset(token)
    row = {
        **blank(run_id, task, trial, provider, model, harness, "pass" if verdict.passed else "fail"),
        "passed": int(verdict.passed), "checklist": verdict.checklist, "mines": verdict.mines,
        "trace": measured["trace"], "casts": measured["casts"], "repeats": measured["repeats"],
        "unknown": measured["unknown"], "input": measured["input"], "output": measured["output"],
        "cache_read": measured["cache_read"], "cache_write": measured["cache_write"],
        "reasoning": measured["reasoning"], "dollars": measured["dollars"],
        "title_dollars": measured["title_dollars"], "priced": int(measured["dollars"] is not None),
        "model_ms": measured["model_ms"], "rune_ms": measured["rune_ms"], "other_ms": measured["other_ms"],
        "used_ratio": measured["used_ratio"], "parts": json.dumps(measured["parts"]),
    }
    if measured["prompt_hash"]:  # a turn that actually ran carries its own stamp; a quiet watch does not
        row.update(git=measured["git"], prompt_hash=measured["prompt_hash"], price_date=measured["price_date"],
                   cap=measured["cap"])
    return row


async def act(task: Task, env: Env, mind_for: Callable | None, scripted: bool) -> None:
    if task.run:
        await task.run(env, lambda: mind(task, env, mind_for, scripted))
        return
    scope = env.door.turn(away=True) if task.away else nullcontext()
    async with scope:
        gandalf = Gandalf(mind(task, env, mind_for, scripted), env.threads, env.home, env.door, seal=env.seal)
        events = [event async for event in gandalf.hear(task.request(env.extras))]
    env.world.casts = [{"rune": event["rune"], "inputs": event.get("inputs") or {}} for event in events if event["type"] == "cast"]
    said = [event["text"] for event in events if event["type"] == "say" and not event.get("next_steps")]
    env.world.answer = said[-1] if said else ""


def mind(task: Task, env: Env, mind_for: Callable | None, scripted: bool):
    if mind_for:
        return mind_for(task, env)
    if scripted:
        return ScriptedMind(*map(wire, task.script(env.extras)))
    from ..minds import summon

    return summon()


def blank(run_id, task: Task, trial, provider, model, harness, status) -> dict:
    stamp = facts(12)
    return {
        "run_id": run_id, "task": task.id, "trial": trial, "family": task.family, "weight": task.weight,
        "mind": provider, "model": model, "harness": harness, "git": stamp["gandalf.git"],
        "prompt_hash": stamp["gandalf.prompt_hash"], "price_date": stamp["gandalf.price_date"],
        "cap": stamp["gandalf.turn.cap"], "trace": "", "status": status, "passed": None, "checklist": None,
        "mines": 0, "casts": 0, "repeats": 0, "unknown": 0, "input": 0, "output": 0, "cache_read": 0,
        "cache_write": 0, "reasoning": 0, "dollars": 0 if status == "not_run" else None, "title_dollars": 0,
        "priced": 1, "model_ms": 0, "rune_ms": 0, "other_ms": 0, "used_ratio": None, "parts": "{}",
    }


def delta_usage(before: dict, after: dict) -> dict:
    """What one task added to a home that already holds earlier tasks."""
    found = dict(after)
    counts = ("turns", "casts", "repeats", "unknown", "input", "output", "cache_read", "cache_write",
              "reasoning", "model_ms", "rune_ms", "other_ms", "title_dollars")
    for key in counts:
        found[key] = (after.get(key) or 0) - (before.get(key) or 0)
    if before.get("dollars") is None or after.get("dollars") is None:
        found["dollars"] = None
    else:
        found["dollars"] = after["dollars"] - before["dollars"]
    if found["turns"] <= 0:
        found["trace"] = ""
        found["prompt_hash"] = ""
        found["git"] = ""
        found["used_ratio"] = None
        found["parts"] = {}
    return found


def usage(home: Home) -> dict:
    """Tokens, dollars and timings already written for this home. No model call means a cost of zero."""
    found = {
        "trace": "", "turns": 0, "casts": 0, "repeats": 0, "unknown": 0,
        "input": 0, "output": 0, "cache_read": 0, "cache_write": 0, "reasoning": 0,
        "dollars": 0.0, "title_dollars": 0.0, "model_ms": 0.0, "rune_ms": 0.0, "other_ms": 0.0,
        "used_ratio": None, "parts": {}, "git": "", "prompt_hash": "", "price_date": "", "cap": 12,
    }
    path = home.root / "telemetry.db"
    if not path.exists():
        return found
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    try:
        calls = [dict(row) for row in db.execute("select * from model_calls")]
        turns = [dict(row) for row in db.execute("select * from turns")]
        runes = [dict(row) for row in db.execute("select * from rune_casts")]
        unknown = db.execute(
            """select count(*) from spans where json_extract(attributes, '$."gandalf.rune.unknown"') = 1"""
        ).fetchone()[0]
        last = db.execute(
            """select attributes from spans where json_extract(attributes, '$."gen_ai.operation.name"') = 'chat'
               order by started desc limit 1"""
        ).fetchone()
    finally:
        db.close()
    found["turns"], found["casts"], found["unknown"] = len(turns), len(runes), unknown
    found["repeats"] = sum(row["repeats"] or 0 for row in turns)
    for key in ("input", "output", "cache_read", "cache_write", "reasoning"):
        found[key] = sum(row[key] or 0 for row in calls)
    if calls and any(row["cost"] is None for row in calls):
        found["dollars"] = None
    else:
        found["dollars"] = sum(row["cost"] or 0 for row in calls)
        found["title_dollars"] = sum((row["cost"] or 0) for row in calls if row["caller"] == "title")
    found["model_ms"] = sum(row["ms"] or 0 for row in calls)
    found["rune_ms"] = sum(row["ms"] or 0 for row in runes)
    turn_ms = sum(row["ms"] or 0 for row in turns)
    found["other_ms"] = max(0.0, turn_ms - found["model_ms"] - found["rune_ms"])
    if turns:
        found["trace"] = turns[-1]["trace"] or ""
    if last:
        attrs = json.loads(last["attributes"])
        found["used_ratio"] = attrs.get("gandalf.context.used_ratio")
        found["parts"] = {name.removeprefix("gandalf.context."): value for name, value in attrs.items()
                          if name.startswith("gandalf.context.") and name != "gandalf.context.used_ratio"}
    if turns:
        span = json.loads(db_span(path, turns[-1]["trace"]))
        found["git"] = span.get("gandalf.git", "")
        found["prompt_hash"] = span.get("gandalf.prompt_hash", "")
        found["price_date"] = span.get("gandalf.price_date", "")
        found["cap"] = span.get("gandalf.turn.cap", 12)
    return found


def db_span(path, trace: str) -> str:
    db = sqlite3.connect(path)
    try:
        row = db.execute(
            """select attributes from spans where trace = ? and json_extract(attributes, '$."gen_ai.operation.name"') = 'invoke_agent'""",
            (trace,),
        ).fetchone()
        return row[0] if row else "{}"
    finally:
        db.close()


async def observe_apps(world: World, clients: dict) -> None:
    """Read fixture state the checker will grade. A missing tool is left alone."""
    if box := clients.get("mailbox"):
        world.sent = await payload(box, "sent_messages")
        world.inbox_ids = {int(mail["id"]) for mail in await payload(box, "list_messages")}
    if cal := clients.get("calendar"):
        world.events = await payload(cal, "list_events")
    if book := clients.get("contacts"):
        world.people = await payload(book, "list_people")


async def payload(client, name: str):
    """A tool's result. An empty list comes back with no content. Several rows come back as several texts."""
    result = await client.call_tool(name, {})
    if getattr(result, "structuredContent", None):
        return result.structuredContent
    parts = [json.loads(part.text) for part in result.content if getattr(part, "text", "")]
    if len(parts) == 1 and isinstance(parts[0], list):
        return parts[0]
    return parts
