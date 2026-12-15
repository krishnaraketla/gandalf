"""A seat is one person's place at Gandalf: their home, their gate, the threads open for them and
their Signal Fires. Nothing in one seat can be reached from another."""

import asyncio

from ..agent.threads import open_threads
from ..agent.unattended import lighter
from ..customers import Customers
from ..gate import Doorkeeper
from ..home import Home
from ..signal_fire import tend
from .gate import WebGate


class Seat:
    def __init__(self, name: str, home: Home):
        self.name, self.home, self.gate, self.ready = name, home, WebGate(), asyncio.Event()
        self.door, self.threads, self.sessions = Doorkeeper(self.gate, self.gate), {}, {}
        self.drop = lambda name: None  # set once the seat's threads are open

    async def keep(self, summon, tick: float) -> None:
        """Holds the seat open, and its fires burning, in a task of its own until it is cancelled."""
        try:
            async with open_threads(self.home, self.door) as (self.threads, self.sessions, self.drop):
                self.ready.set()
                await tend(self.home.spellbook, self.home.record,
                           lighter(self.home, self.door, summon, self.threads, self.sessions, self.gate), tick)
        finally:
            self.ready.set()


class Seats:
    def __init__(self, house: Home, summon, tick: float):
        self.customers, self.summon, self.tick, self.taken = Customers(house), summon, tick, {}

    def open(self) -> None:
        """Everyone's seat, so their fires burn whether or not they are here."""
        for name in ("", *self.customers.names()):
            self.take(name, self.customers.home(name))

    def take(self, name: str, home: Home) -> Seat:
        if name not in self.taken:
            self.taken[name] = seat = Seat(name, home)
            seat.task = asyncio.create_task(seat.keep(self.summon, self.tick))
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
