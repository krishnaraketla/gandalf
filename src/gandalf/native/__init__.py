"""Gandalf's native runes: the ones he is born with, not forged from an app or found on a server.

Each rune is one file, native/<thread>/<rune>.py, holding one async function marked @rune. Its
name is the function's name, its description is the docstring, its inputs are the arguments after
`kit`, each written as Annotated[str, "what it is"]. The folder is the thread it is served on.
Adding a rune is adding a file: nothing else changes. `gandalf runes` lists them all."""

import asyncio
import importlib
import inspect
import json
import pkgutil
import secrets
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import get_args, get_type_hints

from mcp.server.lowlevel import Server
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from ..gate import Doorkeeper
from ..home import Home
from ..mithril.outside import brief

# Reads are free. Anything that writes, sends, deletes, pays, installs or speaks for the user stops at the gate.
KINDS = {
    "read": "read rune",                      # never asks
    "keep": "changes only your own notes", # Gandalf's Chronicle, Horizon and fires, never the user's world
    "write": "write rune, asks for approval",  # the harness asks first, showing the exact inputs
    "asks": "write rune, asks for approval",   # a write that asks the user itself, to show more than its inputs
}
TRUSTED = {"chronicle", "horizon", "fires", "grimoire", "user", "mithril", "show"}  # threads whose results are not outside content
DOUBTED = {"horizon.read"}  # but for these runes: the notes of an event brought in may be anyone's words


def trusted(rune: str) -> bool:
    return rune.partition(".")[0] in TRUSTED and rune not in DOUBTED


@dataclass
class Kit:
    """What a native rune may use."""

    home: Home
    door: Doorkeeper
    join: Callable = None   # join(card): opens an admitted outside thread at once
    drop: Callable = None   # drop(name): closes one
    sessions: dict = field(default_factory=dict)  # browser pages by name, which the live view shows
    later: Callable = None  # later(callback): closed when the threads close
    summon: Callable = None  # summon() -> a mind, for a companion's own turns
    threads: dict = field(default_factory=dict)  # every open thread by name, as Gandalf casts through them
    jobs: dict = field(default_factory=dict)     # background work by id: commands and companions


@dataclass
class Job:
    """Work that goes on after the cast that began it: a background command or a companion's task."""

    id: str
    kind: str       # command or companion
    what: str       # the command, or the task in the user's words
    chat: str       # where it tells the user when it ends
    started: datetime = field(default_factory=lambda: datetime.now().astimezone())
    state: str = "running"  # running, done, failed or stopped
    outcome: str = ""
    steps: list = field(default_factory=list)  # a companion's casts so far
    task: asyncio.Task | None = None
    stop: Callable = None   # stop() ends it early

    def line(self) -> str:
        return f"{self.id}  {self.kind}  {self.state}  since {self.started:%H:%M}  {self.what[:80]}"


def job_id(kind: str) -> str:
    return f"{kind[:3]}-{secrets.token_hex(2)}"


async def tell(kit: Kit, event: dict) -> None:
    """Puts an event in the user's chat: kept in it, and shown on their page if one is open (or held until one opens)."""
    from ..agent.unattended import report
    await report(kit.home, getattr(kit.door.gate, "tell", None) and kit.door.gate, {"chat": kit.door.chat or "", **event})


def rune(kind: str):
    if kind not in KINDS:
        raise ValueError(f"a rune is one of {', '.join(KINDS)}, not {kind!r}")

    def mark(work):
        work.kind = kind
        return work

    return mark


def found() -> dict[str, dict[str, Callable]]:
    """Every native rune, by thread and then by name, found by walking this folder."""
    threads = {}
    for folder in pkgutil.iter_modules(__path__):
        package = importlib.import_module(f"{__name__}.{folder.name}")
        for file in pkgutil.iter_modules(package.__path__):
            module = importlib.import_module(f"{package.__name__}.{file.name}")
            for work in vars(module).values():
                if getattr(work, "kind", None) and work.__module__ == module.__name__:
                    threads.setdefault(folder.name, {})[work.__name__] = work
    return threads


def inputs(work) -> dict[str, str]:
    hints = get_type_hints(work, include_extras=True)
    return {name: get_args(hint)[1] for name, hint in hints.items() if name not in ("kit", "return")}


def optional(need: dict[str, str]) -> set[str]:
    """An input whose description says it may be empty can be left out; the harness fills ""."""
    return {name for name, what in need.items() if "empty" in what.lower()}


def ready(rune: str, work, given: dict) -> dict[str, str]:
    """The inputs a cast may run with. Omitted empty inputs become "". Missing or extra keys are named."""
    need = inputs(work)
    spare = optional(need)
    missing = [name for name in need if name not in spare and name not in given]
    extra = [name for name in given if name not in need]
    if missing or extra:
        bits = []
        if missing:
            bits.append(f"is missing {', '.join(missing)}")
        if extra:
            bits.append("takes no inputs" if not need else f"does not take {', '.join(extra)}")
        raise ValueError(f"{rune} {' and '.join(bits)}")
    return {name: given[name] if name in given else "" for name in need}


def tool(work) -> Tool:
    need = inputs(work)
    properties = {name: {"type": "string", "description": what} for name, what in need.items()}
    required = [name for name in need if name not in optional(need)]
    return Tool(name=work.__name__, description=f"{' '.join(inspect.getdoc(work).split())} ({KINDS[work.kind]})",
                input_schema={"type": "object", "properties": properties, "required": required})


def offered(thread: str, kit: Kit, runes: dict[str, Callable] | None = None) -> dict[str, Callable]:
    """The runes of one native thread that may be listed. A thread that needs a sign-in lists only connect until then."""
    runes = found()[thread] if runes is None else runes
    try:
        package = importlib.import_module(f"{__name__}.{thread}")
    except ModuleNotFoundError:
        return runes
    check = getattr(package, "connected", None)
    if check is None or check(kit):
        return runes
    return {name: work for name, work in runes.items() if name == "connect"}


def serve(thread: str, kit: Kit) -> Server:
    """One native thread, as an MCP server inside Gandalf's own process."""
    runes = found()[thread]

    async def list_tools(context, params) -> ListToolsResult:
        return ListToolsResult(tools=[tool(work) for work in offered(thread, kit, runes).values()])

    async def call_tool(context, params) -> CallToolResult:
        given = params.arguments or {}
        try:
            work = runes[params.name]
            given = ready(f"{thread}.{params.name}", work, given)
            ask = f"Approve this write?\n{thread}.{params.name} {json.dumps(given, ensure_ascii=False)}"
            if work.kind == "write" and not await kit.door.approve(ask):
                said = "Not done: refused at the approval gate"
            else:
                said = await work(kit, **given)
        except Exception as problem:  # a rune's failure is told to Gandalf, never raised into his turn
            said = f"Not done: {brief(str(problem)) or type(problem).__name__}"
        return CallToolResult(content=[TextContent(type="text", text=said)], is_error=said.startswith("Not done"))

    return Server(thread, on_list_tools=list_tools, on_call_tool=call_tool)
