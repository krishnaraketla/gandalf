"""Admitting an outside thread: the user sees what will be opened, then what it offers, and says
yes twice. Only then are its tools pinned and the thread kept."""

from urllib.parse import urlsplit

from mcp.types import Tool

from .. import native, watch
from ..errors import ThreadDown
from ..gate import Doorkeeper
from ..home import Home
from .outside import Pinned, Thread, brief, mark, reads, why
from .reach import reach
from .signed import KEPT
from .signin import desk_of, sign_in


async def connect(home: Home, door: Doorkeeper, card: Thread) -> str:
    """Returns what came of it, in plain words."""
    if card.name in {*native.found(), *(app.name for app in home.grimoire.apps())}:
        return f"Not done: {card.name} is already the name of an app with runes."
    if not await door.approve(opening(card)):
        return "Not done: the thread was not opened."
    typed = [name for name in card.secrets if not home.strongbox.get(card.name, name)]
    try:
        for name in typed:
            if not (secret := await door.ask(card.name, name, card.secrets[name] or "its key")):
                raise ThreadDown(f"{card.name} needs {name}, and none was given")
            home.strongbox.put(card.name, name, secret)
        if not card.secrets and (desk := await desk_of(card)):
            card = card.model_copy(update={"sign_in": True})
            with watch.span(f"thread.sign_in {card.name}", **{"gandalf.thread.name": card.name}):
                await sign_in(card, desk, home.strongbox, door.usher)
            home.record.note("signed_in", app=card.name, at=urlsplit(desk["token_endpoint"]).netloc)
        if not (tools := await offered(card, home.strongbox)):
            raise ThreadDown(f"{card.name} offers no tools")
        if not await door.approve(offering(card, tools)):
            raise ThreadDown("its tools were not admitted")
    except ThreadDown as problem:
        for name in [*typed, KEPT]:  # a key or a sign-in for a thread that was never kept is not kept either
            home.strongbox.forget(card.name, name)
        return f"Not done: {problem}"
    home.threads.save(card.model_copy(update={"tools": {t.name: Pinned(reads=reads(t), mark=mark(t)) for t in tools}}))
    home.record.note("thread_admitted", app=card.name, where=card.where, tools=[t.name for t in tools])
    return f"Done. {card.name} is connected with {len(tools)} tools."


def cut(home: Home, card: Thread) -> None:
    """Forgets a thread, and everything the Strong Box held for it."""
    home.threads.cut(card.name)
    for secret in [*card.secrets, KEPT]:
        home.strongbox.forget(card.name, secret)
    home.record.note("thread_cut", app=card.name)


async def offered(card: Thread, strongbox) -> list[Tool]:
    try:
        with watch.span(f"thread.connect {card.name}", **{"gandalf.thread.name": card.name}) as span:
            async with reach(card, strongbox) as client:
                tools = (await client.list_tools()).tools
            span.set_attribute("gandalf.thread.tools", len(tools))
            return tools
    except ThreadDown:
        raise
    except Exception as problem:  # whatever the other side did, the thread is simply down
        raise ThreadDown(f"could not reach {card.name}: {why(problem)}") from None


def opening(card: Thread) -> str:
    how = (f"It calls the API this spec describes: {card.url}" if card.api else
           f"It connects to: {card.url}\n  If it asks for a sign-in, your browser opens for you to do it."
           if card.url else f"It runs this program on this machine: {card.where}")
    given = f"\n  It is given from the Strong Box: {', '.join(card.secrets)}" if card.secrets else ""
    source = f"\n  Listed in the MCP Registry as {card.found}." if card.found else ""
    return f"Open a mithril thread to {card.name}?\n  {how}{given}{source}\n  Its tools were written by someone else."


def offering(card: Thread, tools: list[Tool]) -> str:
    lines = [f"  {'read ' if reads(tool) else 'WRITE'} {tool.name}: {brief(tool.description, 80)}" for tool in tools]
    return "\n".join([f"Admit {card.name}'s {len(tools)} tools?", *lines, "  Reads run without asking. Every WRITE asks first."])
