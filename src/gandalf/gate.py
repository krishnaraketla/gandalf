"""The approval gate: every write waits here for the user's yes."""

import asyncio
from contextlib import asynccontextmanager
from typing import Protocol

from . import watch
from .keyhole import ClosedKeyhole


class Gate(Protocol):
    async def approve(self, request: str) -> bool: ...


class TerminalGate:
    """Asks the person at the keyboard."""

    async def approve(self, request: str) -> bool:
        answer = await asyncio.to_thread(input, f"\n{request}\nApprove? [y/N] ")
        return answer.strip().lower() == "y"

    async def choose(self, question: str, options: list[str]) -> str | None:
        listed = "\n".join(f"  {number}. {option}" for number, option in enumerate(options, 1))
        answer = (await asyncio.to_thread(input, f"\n{question}\n{listed}\nYour choice: ")).strip()
        return options[int(answer) - 1] if answer.isdigit() and 0 < int(answer) <= len(options) else answer or None


class FixedGate:
    """Always gives the same answer: closed for unattended runs, open or closed in tests."""

    def __init__(self, answer: bool, choice: str | None = None):
        self.answer, self.choice, self.asked = answer, choice, []

    async def approve(self, request: str) -> bool:
        self.asked.append(request)
        return self.answer

    async def choose(self, question: str, options: list[str]) -> str | None:
        self.asked.append(question)
        return self.choice


class Doorkeeper:
    """Stands between Gandalf and the user, at the gate and the Keyhole. One turn at a time; and
    while the user is away (a Signal Fire's turn) nobody is asked, so every write is refused."""

    def __init__(self, gate: Gate, keyhole=None):
        self.gate, self.keyhole, self.away, self.busy = gate, keyhole, False, asyncio.Lock()
        self.heard = False  # whether the conversation holds content from outside: a web page, a file, an app
        self.chat = None    # the chat this turn belongs to, where what it tells the user is kept

    async def choose(self, question: str, options: list[str]) -> str | None:
        """The user's pick, or what they typed instead; None while they are away."""
        return None if self.away else await self.gate.choose(question, options)

    async def approve(self, request: str) -> bool:
        """The span's length is how long the user took to answer."""
        with watch.span("approval", **{"gandalf.away": self.away}) as span:
            watch.content(span, request=request)
            granted = not self.away and await self.gate.approve(request)
            span.set_attribute("gandalf.approval.granted", granted)
            return granted

    async def hand_over(self, why: str, url: str) -> bool:
        """Gives the user the browser, through the live view, until they hand it back. False when they cannot take it:
        they are away, or this gate has no live view (the terminal)."""
        if self.away or not hasattr(self.gate, "hand_over"):
            return False
        with watch.span("handover", **{"gandalf.away": self.away}):
            return await self.gate.hand_over(why, url)

    async def ask(self, app: str, name: str, what: str) -> str | None:
        """Whether a secret was given is kept, never the secret."""
        with watch.span("keyhole", **{"gandalf.away": self.away, "gandalf.keyhole.app": app}) as span:
            secret = None if self.away or not self.keyhole else await self.keyhole.ask(app, name, what)
            span.set_attribute("gandalf.keyhole.given", bool(secret))
            return secret

    @property
    def usher(self):
        """Who walks the user through a sign-in: nobody, while they are away."""
        return ClosedKeyhole() if self.away or not self.keyhole else self.keyhole

    @asynccontextmanager
    async def turn(self, away: bool = False, chat: str | None = None):
        async with self.busy:
            self.away, self.heard, self.chat = away, False, chat
            try:
                yield
            finally:
                self.away, self.chat = False, None
