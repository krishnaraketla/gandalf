"""The gate and the Keyhole in the browser: a card in the chat, and the cast waits for the user."""

import asyncio
from secrets import token_hex


class WebGate:
    def __init__(self):
        self.show = None                     # how to reach the open chat
        self.kind = self.waiting = None      # the card on screen, and the answer being waited for
        self.asked = None                    # the page that card was shown to
        self.id = None                       # which card it is, so a late answer to the last one cannot answer this
        self.wanted = None                   # the one secret the Keyhole is open for: [app, name]
        self.held = []                       # what a fire told the user while no chat was open
        self.one = asyncio.Lock()            # one card at a time: a companion's card waits for Gandalf's to be answered

    async def tell(self, event: dict) -> None:
        """Shows the open chat, or holds it until a chat opens."""
        if self.show:
            return await self.show(event)
        self.held.append(event)

    async def opened(self, show) -> None:
        self.show = show
        while self.held:
            await show(self.held.pop(0))

    async def approve(self, request: str) -> bool:
        return await self.card("approval", text=request) is True

    async def choose(self, question: str, options: list[str]) -> str | None:
        chosen = await self.card("choice", text=question, options=options)
        return str(chosen) if chosen else None

    async def ask(self, app: str, name: str, what: str) -> str | None:
        self.wanted = [app, name]
        return await self.card("keyhole", app=app, name=name, text=what) or None

    async def details(self, app: str, wanted: dict[str, str], problem: str) -> dict[str, str] | None:
        """The sign-in card: shown the first time, and shown again to be edited when a try fails."""
        self.wanted = [app, *wanted]
        return await self.card("signin", app=app, fields=wanted, problem=problem)

    async def hand_over(self, why: str, url: str) -> bool:
        """The browser is the user's until they press Hand back on the card or in the live view."""
        return await self.card("handover", text=why, url=url) is True

    async def sent(self, app: str, url: str) -> str | None:
        return await self.card("signing", app=app, url=url)

    async def signed(self, app: str) -> None:
        if self.show:
            await self.show({"type": "signed", "app": app})

    async def card(self, kind: str, **details):
        async with self.one:
            if not self.show:
                return None  # nobody is there to ask
            self.kind, self.asked, self.waiting = kind, self.show, asyncio.get_running_loop().create_future()
            self.id = token_hex(4)
            await self.show({"type": kind, "card": self.id, **details})
            return await self.waiting

    def answer(self, kind: str | None, value, by=None, card=None) -> None:
        """Answers the card on screen. An answer to any other kind of card, from a page that was not
        shown this one, or naming another card, is ignored."""
        if (self.waiting and not self.waiting.done() and kind in (None, self.kind) and by in (None, self.asked)
                and card in (None, self.id)):
            self.waiting.set_result(value)
