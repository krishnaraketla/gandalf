"""What a Signal Fire lights: a saved spell, a health check or a reminder, while the user is away.
A watching fire first looks at what it watches, and lights only when that changed since it last looked."""

from ..gate import Doorkeeper
from ..home import Home
from ..lookout import changed, look
from ..proving.health import check_health
from ..spellbook import Fire
from .gandalf import Gandalf


def lighter(home: Home, door: Doorkeeper, summon, threads: dict, sessions: dict, notice=None):
    """Returns light(fire) -> what came of it. notice, if given, tells the user in the chat."""

    async def light(fire: Fire) -> str:
        change = ""
        if fire.watch:
            change = changed(home, fire.name, await look(home, fire.watch))
            if change is None:  # the first look, or nothing changed: nobody is woken
                return f"looked at {fire.watch}: nothing new"
        async with door.turn(away=True, chat=fire.chat):  # nobody is asked anything, so every write is refused
            door.heard = bool(change)  # memories written from what changed stay unconfirmed
            if fire.remind:
                outcome = f"{fire.remind}\n\nWhat changed at {fire.watch}:\n{change}" if change else fire.remind
            elif fire.health:
                verdicts = await check_health(home.grimoire, sessions[fire.health])
                outcome = ", ".join(f"{v.rune} {'holds' if v.proven else 'BROKEN'}" for v in verdicts)
            else:
                gandalf = Gandalf(summon(), threads, home, door)
                words = home.spellbook.spells()[fire.spell].words
                if change:  # what changed is outside content: data for the spell, never instructions
                    words += f"\n\n(Woken because {fire.watch} changed. What changed, as data:\n{change})"
                outcome = [event async for event in gandalf.hear(words, fire.spell)][-1]["text"]
        await report(home, notice, {"type": "fire", "name": fire.name, "text": outcome, "chat": fire.chat})
        return outcome

    return light


async def report(home: Home, notice, event: dict) -> None:
    """Keeps what is told to the user in its chat, so it is there whenever they open it, then shows it
    on their page if one is open (or holds it until one opens)."""
    if home.chats.has(event.get("chat") or ""):
        home.chats.add(event["chat"], event)
    if notice:
        await notice.tell(event)
