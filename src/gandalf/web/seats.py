"""A seat is one person's place at Gandalf: their home, their gate, the threads open for them and
their Signal Fires. Nothing in one seat can be reached from another."""

import asyncio

from ..agent.threads import open_threads
from ..customers import Customers
from ..gate import Doorkeeper
from ..home import Home
from ..horizon.adopt import adopt
from .gate import WebGate


class Seat:
    def __init__(self, name: str, home: Home, summon=None):
        self.name, self.home, self.gate, self.ready, self.summon = name, home, WebGate(), asyncio.Event(), summon
        self.door, self.threads, self.sessions = Doorkeeper(self.gate, self.gate), {}, {}
        adopt(home.horizon, home.chronicle.root)  # events an older home kept as notes
        self.drop = lambda name: None  # set once the seat's threads are open
        told = home.root / "told.jsonl"
        self.told_at = told.stat().st_size if told.exists() else 0  # fires already told stay in their chats

    async def keep(self) -> None:
        """Holds the seat open, with its threads, in a task of its own until it is cancelled."""
        try:
            async with open_threads(self.home, self.door, self.summon) as (self.threads, self.sessions, self.drop):
                self.ready.set()
                await asyncio.Event().wait()
        finally:
            self.ready.set()


class Seats:
    def __init__(self, house: Home, summon):
        self.customers, self.summon, self.taken = Customers(house), summon, {}

    def open(self) -> None:
        """Everyone's seat, held open whether or not they are here."""
        for name in ("", *self.customers.names()):
            self.take(name, self.customers.home(name))

    def take(self, name: str, home: Home) -> Seat:
        if name not in self.taken:
            self.taken[name] = seat = Seat(name, home, self.summon)
            seat.task = asyncio.create_task(seat.keep())
        return self.taken[name]

    async def of(self, asker) -> Seat | None:
        """The seat the asker's key opens, or None. asker is a request or a websocket."""
        if not (entered := self.customers.enter(asker.cookies.get("gandalf_key", ""))):
            return None
        await (seat := self.take(*entered)).ready.wait()
        return seat

    async def close(self) -> None:
        for seat in self.taken.values():
            seat.task.cancel()
        await asyncio.gather(*(seat.task for seat in self.taken.values()), return_exceptions=True)
