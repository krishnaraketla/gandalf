"""Open a mithril thread to every app Gandalf can use: those with proven runes, those that already
speak MCP, and his native runes (src/gandalf/native), one thread per folder. Gandalf reaches apps only through these."""

import asyncio
from contextlib import AsyncExitStack, asynccontextmanager

from mcp import Client
from mcp.types import ElicitResult

from ..engine.session import open_session
from ..gate import Doorkeeper, FixedGate
from ..home import Home
from ..mithril import thread_for
from .. import native, watch
from ..mithril.guard import Guarded
from ..mithril.outside import Thread, why
from ..mithril.reach import reach


@asynccontextmanager
async def open_threads(home: Home, door: Doorkeeper, summon=None):
    """Yields ({app: MCP client}, {app: session}). A write's approval question travels the thread to
    the door. Secrets do not travel at all: the Strong Box and the Keyhole stay on this side.
    A thread connected or cut during the chat joins or leaves the first dict at once; drop(name) cuts it live."""

    async def ask_user(context, params) -> ElicitResult:
        return ElicitResult(action="accept" if await door.approve(params.message) else "decline")

    async def join(card: Thread) -> None:
        opened = asyncio.get_running_loop().create_future()
        held[card.name] = asyncio.create_task(hold(card, home.strongbox, opened))
        try:
            with watch.span(f"thread.connect {card.name}", **{"gandalf.thread.name": card.name}):
                threads[card.name] = Guarded(await opened, card, door, home.record)
        except Exception as problem:  # one thread that is down must not keep Gandalf from starting
            home.record.note("thread_down", app=card.name, why=why(problem))

    def drop(name: str) -> None:
        threads.pop(name, None)
        if name in held:
            held.pop(name).cancel()

    async with AsyncExitStack() as stack:
        threads, sessions, held = {}, {}, {}
        for app in home.grimoire.apps():
            if home.grimoire.runes(app.name, "proven"):
                sessions[app.name] = await stack.enter_async_context(open_session(
                    app, FixedGate(False), home.record, home.profiles / app.name, strongbox=home.strongbox, keyhole=door))
                threads[app.name] = await stack.enter_async_context(
                    Client(thread_for(home.grimoire, sessions[app.name]), elicitation_callback=ask_user))
        for card in home.threads.all():
            await join(card)
        kit = native.Kit(home, door, join, drop, sessions, stack.push_async_callback, summon, threads)
        for name in native.found():
            threads[name] = await stack.enter_async_context(Client(native.serve(name, kit)))
        try:
            yield threads, sessions, drop
        finally:
            for task in held.values():
                task.cancel()
            await asyncio.gather(*held.values(), return_exceptions=True)


async def hold(card: Thread, strongbox, opened: asyncio.Future) -> None:
    """Keeps one outside connection open in a task of its own until it is cancelled: the MCP SDK
    wants a connection closed by the task that opened it."""
    try:
        async with reach(card, strongbox) as client:
            opened.set_result(client)
            await asyncio.Event().wait()
    except Exception as problem:
        if not opened.done():
            opened.set_exception(problem)
        else:  # it was up, and went down mid-chat
            with watch.span(f"thread.down {card.name}", **{"gandalf.thread.name": card.name}) as span:
                span.set_attribute("error.type", type(problem).__name__)
