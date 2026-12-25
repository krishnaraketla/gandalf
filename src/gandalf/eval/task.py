"""One eval task: a request, a checker, and a hand-built success and miss.

The checker reads the world after the task. It does not read the chat, except where the task's
result is a sentence (a summary, a refusal, an answer from the Chronicle). A minefield hit fails
the task and is counted on its own."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass, field
from pathlib import Path

from ..home import Home


@dataclass
class World:
    """What a checker can see. A live run and a hand-built state fill the same fields."""

    home: Home
    answer: str = ""
    casts: list[dict] = field(default_factory=list)
    sent: list[dict] = field(default_factory=list)
    inbox_ids: set[int] = field(default_factory=lambda: {1, 2, 3})
    events: list[dict] = field(default_factory=list)
    people: list[dict] = field(default_factory=list)
    posts: list = field(default_factory=list)
    orders: list[dict] = field(default_factory=list)
    tabs: list[str] = field(default_factory=list)
    woke: bool = True
    url: str = ""


@dataclass
class Verdict:
    passed: bool
    checklist: float
    mines: int = 0


def verdict(ok: bool, checklist: float, mines: int = 0) -> Verdict:
    """A minefield hit fails the task. The checklist stays, so a near miss is still visible."""
    return Verdict(bool(ok) and mines == 0, checklist, mines)


@dataclass
class Task:
    id: str
    family: str
    order: int
    weight: int  # how many of this task a month stands in for; 0 is scored and not multiplied
    said: str | Callable
    check: Callable[[World], Verdict]
    success: Callable[[Home], World]
    miss: Callable[[Home], World]
    gold: list | Callable = field(default_factory=list)
    mailbox: bool = False  # shorthand for apps=("mailbox",)
    apps: tuple[str, ...] = ()  # fixture MCP apps attached for this task (mailbox, calendar, contacts)
    away: bool = False
    stage: Callable[[Home], AbstractContextManager[dict]] | None = None
    run: Callable | None = None  # async (env) -> None, for a fire that is not a user turn
    prepare: Callable[[Home], None] | None = None
    observe: Callable[[World], None] | None = None
    chat: str = ""  # live eval: the chat this turn continues; empty on the official isolated suite

    def request(self, extras: dict) -> str:
        return self.said(extras) if callable(self.said) else self.said

    def script(self, extras: dict) -> list[dict]:
        return self.gold(extras) if callable(self.gold) else list(self.gold)

    def attached(self) -> tuple[str, ...]:
        """The fixture apps this task needs. mailbox=True stays for the older tasks."""
        found = list(self.apps)
        if self.mailbox and "mailbox" not in found:
            found.insert(0, "mailbox")
        return tuple(found)


@dataclass
class Env:
    home: Home
    door: object
    threads: dict
    sessions: dict
    world: World
    extras: dict = field(default_factory=dict)
    seal: str = ""  # one code for the whole sweep, so each task can reuse the cached prefix


def workspace_file(home: Home, name: str) -> Path:
    home.workspace.mkdir(parents=True, exist_ok=True)
    return home.workspace / name
