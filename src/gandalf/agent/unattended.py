"""What a Signal Fire lights: a saved spell, a health check or a reminder, while the user is away.
A watching fire first looks at what it watches, and lights only when that changed since it last looked."""

from ..gate import Doorkeeper
from ..home import Home
from ..lookout import changed, look
from ..minds.mind import Message
from ..proving.health import check_health
from ..spellbook import Fire
from .gandalf import Gandalf


def lighter(home: Home, door: Doorkeeper, summon, threads: dict, sessions: dict, notice=None, seal: str = ""):
    """Returns light(fire) -> what came of it. notice, if given, tells the user in the chat.
    seal is the eval sweep's shared code; a fire lit from a chat uses that chat's code."""

    async def light(fire: Fire) -> str:
        change = ""
        if fire.watch:
            change = changed(home, fire.name, await look(home, fire.watch))
            if change is None:  # the first look, or nothing changed: nobody is woken
                return f"looked at {fire.watch}: nothing new"
        async with door.turn(away=True, chat=fire.chat):  # nobody is asked anything, so every write is refused
            if fire.remind:
                outcome = f"{fire.remind}\n\nWhat changed at {fire.watch}:\n{change}" if change else fire.remind
            elif fire.health:
                verdicts = await check_health(home.grimoire, sessions[fire.health])
                outcome = ", ".join(f"{v.rune} {'holds' if v.proven else 'BROKEN'}" for v in verdicts)
            else:
                code = seal or (home.chats.seal(fire.chat) if fire.chat and home.chats.has(fire.chat) else "")
                gandalf = Gandalf(summon(), threads, home, door, seal=code)
                if change:  # what changed is outside content: data for the spell, never instructions
                    gandalf.talk.append(Message("outside", f"Woken because {fire.watch} changed. What changed:\n{change}"))
                outcome = [event async for event in gandalf.hear(home.spellbook.spells()[fire.spell].words, fire.spell)][-1]["text"]
        await report(home, notice, {"type": "fire", "name": fire.name, "text": outcome, "chat": fire.chat})
        return outcome

    return light


async def report(home: Home, notice, event: dict) -> None:
    """Keeps what is told to the user in its chat, so it is there whenever they open it, then shows it
    on their page if one is open (or holds it until one opens). A phone that asked for push is told
    even when no page is open. A fire the scheduler lit is left for the web app to pick up."""
    from ..push import shout, told

    if home.chats.has(event.get("chat") or ""):
        home.chats.add(event["chat"], event)
    if notice:
        await notice.tell(event)
    else:
        told(home.root, event)
    try:
        await shout(home.root, event)
    except Exception:
        pass
