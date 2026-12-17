"""fellowship: companions. Gandalf sends one off with a self-contained task and carries on talking with the
user; the companion works through the same runes in the background and its answer comes to the chat when it is
done. A companion asks at the user's own gate, its cards saying who asks, and while the user is away it can
write nothing. It cannot send companions of its own."""

MOVES = 30   # a companion's task may take more moves than one answer
AT_ONCE = 3  # companions working at the same time


class Labelled:
    """The user's own gate, with each question saying which companion asks."""

    def __init__(self, gate, who: str):
        self.gate, self.who = gate, who

    async def approve(self, request: str) -> bool:
        return await self.gate.approve(f"{self.who} asks: {request}")

    async def choose(self, question: str, options: list[str]) -> str | None:
        return await self.gate.choose(f"{self.who} asks: {question}", options)

    def __getattr__(self, name):
        return getattr(self.gate, name)
