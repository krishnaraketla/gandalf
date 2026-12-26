"""The commands for talking to Gandalf, and for what he keeps: secrets, spells and Signal Fires."""

import asyncio

import typer
import uvicorn
from pydantic import ValidationError

from ..customers import Customers
from ..strongbox import belongs_to_house
from ..gate import Doorkeeper, FixedGate, TerminalGate
from ..home import home
from ..horizon.adopt import adopt
from ..scheduler import ensure as ensure_scheduler
from ..keyhole import ClosedKeyhole, TerminalKeyhole
from ..minds import summon
from .. import native, watch
from ..signal_fire import light_home
from ..spellbook import Fire, Spell
from ..web.app import build
from .gandalf import Gandalf
from .threads import open_threads
from .unattended import lighter

SHOW = {"cast": "  cast {rune} {inputs}", "result": "  {text:.300}", "remembered": "  remembered in the {scroll} scroll: {text}",
        "grew": "  added to his soul: {text}", "kept": "  {text}", "say": "gandalf> {text}"}


async def chat():
    """Talk to Gandalf in the terminal. /name casts a saved spell; an empty line ends the chat."""
    door = Doorkeeper(TerminalGate(), TerminalKeyhole())
    adopt(home.horizon, home.chronicle.root)  # events an older home kept as notes
    async with open_threads(home, door, summon) as (threads, _, _):
        gandalf = Gandalf(summon(), threads, home, door)
        while said := (await asyncio.to_thread(input, "\nyou> ")).strip():
            async for event in gandalf.hear(*home.spellbook.words_for(said)):
                typer.echo(SHOW[event["type"]].format(**event))


def web(port: int = 8700):
    """Talk to Gandalf in the browser, at http://127.0.0.1:8700. Signal Fires are lit by `gandalf light`, not here."""
    ensure_scheduler(home.root)  # this home's own scheduler, so a fire set here goes off here
    uvicorn.run(build(home, summon), host="127.0.0.1", port=port)


async def light():
    """Light the Signal Fires that are due in this home, then stop. This home's scheduler runs this every minute."""
    door = Doorkeeper(FixedGate(False), ClosedKeyhole())  # nobody is there to ask, so every write is refused
    watch.here.set(home.root)  # its threads' connections are measured into its own home
    async with open_threads(home, door, summon) as (threads, sessions, _):
        await light_home(home.root, home.spellbook, home.record, lighter(home, door, summon, threads, sessions))


def link(name: str = typer.Argument(""), port: int = 8700):
    """A fresh personal link to the web chat: for customer NAME (given a home of their own if new),
    or for yourself with no name. Their earlier link stops working. Shown once; only its fingerprint is kept.
    A new customer also gets a scheduler of their own, which lights only their home's fires."""
    try:
        key = Customers(home).key(name)
        if name:
            ensure_scheduler(Customers(home).home(name).root)
        typer.echo(f"http://localhost:{port}/#{key}")
    except ValueError as problem:
        raise typer.BadParameter(str(problem))


def customers():
    """Who has a home here besides you."""
    typer.echo("\n".join(Customers(home).names()))


async def keyhole(app: str, name: str, forget: bool = False):
    """Put a secret in the Strong Box by hand (it is not echoed), or --forget one."""
    box = home.strongbox.house if belongs_to_house(app, name) else home.strongbox
    if forget:
        return box.forget(app, name)
    if secret := await TerminalKeyhole().ask(app, name, "typed here, kept in the Strong Box"):
        box.put(app, name, secret)


def runes():
    """List every rune Gandalf has: native (src/gandalf/native), forged from apps, and outside tools."""
    for thread, found in native.found().items():
        for name, work in found.items():
            typer.echo(f"native  {thread}.{name} ({work.kind}): {native.tool(work).description[:90]}")
    for app in home.grimoire.apps():
        for rune in home.grimoire.runes(app.name):
            typer.echo(f"forged  {app.name}.{rune.name} ({rune.kind}, {rune.status}): {rune.description[:80]}")
    for card in home.threads.all():
        for name, pin in card.tools.items():
            typer.echo(f"outside {card.name}.{name} ({'read' if pin.reads else 'write'})")


def spell(name: str, words: str = typer.Argument(""), forget: bool = False):
    """Save a spell: words Gandalf follows whenever you say /name. Or --forget one."""
    home.spellbook.forget(Spell, name) if forget else save(Spell, name=name, words=words)


def fire(name: str, when: str = typer.Argument(""), spell: str = "", health: str = "", remind: str = "", watch: str = "", out: bool = False):
    """Light a Signal Fire: cast --spell NAME, re-prove --health APP, or --remind you of something, at WHEN
    ("07:30", "every 6h", or once at "2026-12-15 17:00"). With --watch (a page's address or a workspace path) it
    looks each time and casts or reminds only when that changed. Or put one --out."""
    if spell and spell not in home.spellbook.spells():
        raise typer.BadParameter(f"there is no spell named {spell}")
    home.spellbook.forget(Fire, name) if out else save(Fire, name=name, when=when, spell=spell, health=health, remind=remind, watch=watch)


def save(kind, **page):
    try:
        home.spellbook.save(kind(**page))
    except ValidationError as problem:
        raise typer.BadParameter(problem.errors()[0]["msg"]) from None
