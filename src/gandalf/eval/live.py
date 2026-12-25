"""A live eval: one Tuesday in one home. The official suite stays isolated.

Each sweep gets its own home. Turns that share a chat title continue that chat. Mail, calendar,
files and spaces stay for the day. `gandalf eval open` shows the chats in the web app.
"""

import json
import os
import secrets
import shutil
import subprocess
import sys
from contextlib import AsyncExitStack, nullcontext
from datetime import datetime, timezone
from pathlib import Path

from .. import watch
from ..agent.gandalf import Gandalf
from ..agent.threads import open_threads
from ..gate import Doorkeeper, FixedGate
from ..home import Home
from ..watch import store
from . import ledger, scenes
from .runner import (
    CEILING,
    APPS,
    blank,
    delta_usage,
    eval_strongbox,
    mind,
    observe_apps,
    usage,
)
from .suite import ROOT
from .task import Env, Task, Verdict, World
from mcp import Client

LIVE = ROOT / "evals" / "live"
HOMES = LIVE / "homes"
LEDGER = LIVE / "ledger.db"
WEB_PORT = 8701
DAY_APPS = ("mailbox", "calendar", "contacts")


async def sweep(tasks: list[Task], *, provider: str, model: str, harness: str,
                trials: int = 1, ceiling: float = CEILING, mind_for=None, scripted: bool = False,
                homes: Path = HOMES, ledger_path: Path = LEDGER) -> tuple[str, Path]:
    """Runs the day in a new home per trial. Returns the run id and the first trial's home."""
    run_id = f"{harness}-{provider}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}"
    previous = {name: os.environ.get(name) for name in ("GANDALF_HARNESS", "GANDALF_MIND", "GANDALF_MODEL")}
    os.environ["GANDALF_HARNESS"] = harness
    if not scripted:
        os.environ["GANDALF_MIND"] = provider
        os.environ["GANDALF_MODEL"] = model
    spent, can_stop = 0.0, True
    dropping = store.drop_content
    store.drop_content = False
    first = None
    try:
        for trial in range(trials):
            home = start_home(homes, run_id, trial)
            remember_run(home, provider, model)
            first = first or home.root
            chats: dict[str, str] = {}
            door = Doorkeeper(FixedGate(True))
            token = watch.here.set(home.root)
            try:
                async with AsyncExitStack() as stack:
                    clients = {name: await stack.enter_async_context(Client(APPS[name]())) for name in DAY_APPS}
                    async with open_threads(home, door) as (threads, sessions, _):
                        threads.update(clients)
                        for task in tasks:
                            if can_stop and spent >= ceiling:
                                ledger.add(ledger_path, blank(run_id, task, trial, provider, model, harness, "not_run"))
                                continue
                            row = await one(task, home, trial, run_id, provider, model, harness,
                                            mind_for, scripted, door, threads, sessions, clients, chats)
                            ledger.add(ledger_path, row)
                            if row["dollars"] is None:
                                can_stop = False
                            else:
                                spent += row["dollars"]
            finally:
                watch.here.reset(token)
    finally:
        store.drop_content = dropping
        for name, value in previous.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
    return run_id, first


def start_home(homes: Path, run_id: str, trial: int) -> Home:
    name = run_id if trial == 0 else f"{run_id}-t{trial + 1}"
    home = Home(homes / name, eval_strongbox())
    home.root.mkdir(parents=True, exist_ok=True)
    scenes.prepare(home)
    (home.root / "eval-chats.json").write_text(json.dumps({"run": run_id, "trial": trial, "chats": []}, indent=2))
    return home


def remember_run(home: Home, mind: str, model: str) -> None:
    """Keep the mind, model, and reasoning effort this Tuesday ran with, so opening chats can match them."""
    (home.root / "eval-run.json").write_text(json.dumps({
        "mind": mind, "model": model, "effort": os.environ.get("GANDALF_EFFORT") or "",
    }, indent=2) + "\n")


async def one(task: Task, home: Home, trial: int, run_id: str, provider: str, model: str, harness: str,
              mind_for, scripted: bool, door, threads, sessions, clients, chats: dict[str, str]) -> dict:
    if task.prepare:
        task.prepare(home)
    before = usage(home)
    world = World(home=home)
    chat = chat_for(home, task, chats)
    try:
        env = Env(home, door, threads, sessions, world)
        stage = task.stage(home) if task.stage else nullcontext({})
        with stage as extras:
            env.extras = dict(extras or {})
            world.url = env.extras.get("url", "")
            await talk(task, env, mind_for, scripted, chat)
            await observe_apps(world, clients)
            if task.observe:
                task.observe(world)
        measured = delta_usage(before, usage(home))
        if task.run:
            world.woke = measured["turns"] > 0
        verdict = task.check(world)
    except Exception as problem:
        world.answer = f"{type(problem).__name__}: {problem}"
        home.chats.add(chat, {"type": "error", "text": world.answer})
        verdict = Verdict(False, 0.0, 0)
        measured = delta_usage(before, usage(home))
    remember(home, task, trial, chat)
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
    if measured["prompt_hash"]:
        row.update(git=measured["git"], prompt_hash=measured["prompt_hash"], price_date=measured["price_date"],
                   cap=measured["cap"])
    return row


def chat_for(home: Home, task: Task, chats: dict[str, str]) -> str:
    title = task.chat or task.id
    if title in chats:
        return chats[title]
    made = home.chats.new()
    home.chats.rename(made["id"], title)
    chats[title] = made["id"]
    return made["id"]


async def talk(task: Task, env: Env, mind_for, scripted: bool, chat: str) -> None:
    """One turn in its chat, kept the way the web app keeps a turn. A later turn sees the earlier ones."""
    request = task.request(env.extras)
    about = secrets.token_hex(4)
    if task.run:
        env.home.chats.add(chat, {"type": "user", "text": request, "id": about})
        await task.run(env, lambda: mind(task, env, mind_for, scripted))
        env.home.chats.add(chat, {"type": "say", "text": env.world.answer or "(no answer)", "id": secrets.token_hex(4)})
        return
    kept = env.home.chats.read(chat)
    gandalf = Gandalf(mind(task, env, mind_for, scripted), env.threads, env.home, env.door, kept,
                      seal=env.home.chats.seal(chat))
    env.home.chats.add(chat, {"type": "user", "text": request, "id": about})
    env.home.chats.add(chat, {"type": "read", "of": about})
    scope = env.door.turn(away=True, chat=chat) if task.away else env.door.turn(chat=chat)
    async with scope:
        events = []
        async for event in gandalf.hear(request, about=about):
            if event["type"] == "say":
                event = {**event, "id": secrets.token_hex(4)}
            env.home.chats.add(chat, event)
            events.append(event)
    env.world.casts = [{"rune": event["rune"], "inputs": event.get("inputs") or {}} for event in events if event["type"] == "cast"]
    said = [event["text"] for event in events if event["type"] == "say" and not event.get("next_steps")]
    env.world.answer = said[-1] if said else ""


def remember(home: Home, task: Task, trial: int, chat: str) -> None:
    path = home.root / "eval-chats.json"
    data = json.loads(path.read_text()) if path.exists() else {"chats": []}
    data["chats"].append({"task": task.id, "chat": task.chat or task.id, "id": chat})
    path.write_text(json.dumps(data, indent=2) + "\n")


def render(rows: list[dict]) -> str:
    """A live day, not the official month mix."""
    if not rows:
        return "No live eval runs yet.\n"
    from .report import BUDGET, project

    tasks = {task.id: task for task in scenes.load()}
    order = {task.id: (task.order, task.chat) for task in tasks.values()}
    lines = ["Gandalf live eval", ""]
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        grouped.setdefault(row["run_id"], []).append(row)
    width = max(len(row["task"]) for row in rows)
    for run_id, run_rows in grouped.items():
        started = [row for row in run_rows if row["status"] != "not_run"]
        passed = [row for row in started if row["passed"]]
        dollars = [row["dollars"] for row in started if row["dollars"] is not None]
        month, missing = project(run_rows, tasks)
        model = next((row.get("model") for row in run_rows), "")
        lines.append(f"{model}  {run_id}")
        lines.append(f"  {len(started)} started, {len(run_rows) - len(started)} not run, {len(passed)} passed")
        lines.append(f"  suite ${sum(dollars):.4f}" if len(dollars) == len(started) else "  suite price unknown")
        if month is not None:
            lines.append(f"  month ${month:.2f} of ${BUDGET}")
        else:
            lines.append("  month not estimated (" + (", ".join(missing) if missing else "no verified price") + ")")
        lines.append(f"  {'turn':<{width}}  chat        status   dollars  checklist")
        for row in sorted(run_rows, key=lambda item: (item["trial"], order.get(item["task"], (0, ""))[0])):
            spent = "" if row["dollars"] is None else f"{row['dollars']:.4f}"
            checklist = "" if row["checklist"] is None else f"{row['checklist']:.2f}"
            chat = order.get(row["task"], (0, ""))[1]
            lines.append(f"  {row['task']:<{width}}  {chat:<10}  {row['status']:<7}  {spent:>7}  {checklist:>9}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def home_for(run_id: str, homes: Path = HOMES) -> Path:
    if not run_id or Path(run_id).name != run_id or not (homes / run_id).is_dir():
        raise ValueError(f"no live sweep named {run_id}")
    return homes / run_id


def gandalf_bin() -> str:
    beside = Path(sys.executable).parent / "gandalf"
    return str(beside) if beside.exists() else (shutil.which("gandalf") or "gandalf")


def sweep_mind(run_id: str, ledger_path: Path = LEDGER) -> tuple[str, str]:
    """The mind and model this live sweep ran with, from its ledger rows."""
    found = next((row for row in ledger.rows(ledger_path) if row.get("run_id") == run_id), None)
    if not found:
        return "", ""
    return str(found.get("mind") or ""), str(found.get("model") or "")


def sweep_effort(run_id: str, homes: Path = HOMES) -> str:
    """The reasoning effort this live sweep ran with, from the home. Empty means the model's default."""
    path = Path(homes) / run_id / "eval-run.json"
    if not path.is_file():
        return ""
    return str(json.loads(path.read_text()).get("effort") or "")


def start_web(run_id: str, port: int = WEB_PORT, homes: Path = HOMES, ledger_path: Path = LEDGER) -> subprocess.Popen:
    """Start the web app on this sweep's home, with that sweep's mind, model, and reasoning effort."""
    from ..minds import DEFAULT_MODEL

    root = home_for(run_id, homes)
    env = os.environ.copy()
    env["GANDALF_HOME"] = str(root)
    mind, model = sweep_mind(run_id, ledger_path)
    if mind in DEFAULT_MODEL and model:
        env["GANDALF_MIND"] = mind
        env["GANDALF_MODEL"] = model
    if effort := sweep_effort(run_id, homes):
        env["GANDALF_EFFORT"] = effort
    else:
        env.pop("GANDALF_EFFORT", None)
    return subprocess.Popen([gandalf_bin(), "web", "--port", str(port)], env=env)


def open_web(run_id: str, port: int = WEB_PORT, homes: Path = HOMES, ledger_path: Path = LEDGER) -> None:
    """Launch the web app on this sweep's home. A new process, so it does not use the caller's home."""
    start_web(run_id, port, homes, ledger_path).wait()
