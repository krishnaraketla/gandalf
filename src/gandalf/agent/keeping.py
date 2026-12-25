"""Changing the spellbook: save a spell, light a Signal Fire, put one out. The grimoire and fires
runes call this.
Saving a spell and putting a fire out are shown to the user first and happen only on their yes.
Lighting a fire the user asked for happens at once: their request is the yes."""

from collections.abc import Callable
from datetime import datetime

from pydantic import ValidationError

from ..gate import Doorkeeper
from ..home import Home
from ..lookout import target
from ..spellbook import Fire, Spell

async def keep(move: dict, home: Home, door: Doorkeeper) -> str:
    """Returns what came of the move, in words the mind and the user can both read."""
    try:
        ask, change = plan(move, home)
    except ValidationError as problem:
        return f"Not done: {problem.errors()[0]['msg']}"
    except ValueError as problem:
        return f"Not done: {problem}"
    approved = (not door.away) if "light_fire" in move else await door.approve(ask)
    home.record.note("spellbook", asked=ask, approved=approved)
    if not approved:
        return "Not done: the user did not approve it." if "light_fire" not in move else "Not done: nobody is here to light it."
    change()
    return f"Done. {ask.splitlines()[1].strip()}"


def plan(move: dict, home: Home) -> tuple[str, Callable[[], None]]:
    """The question to put to the user, and the change to make on a yes."""
    book = home.spellbook
    if name := move.get("put_out"):
        if name not in {fire.name for fire in book.fires()}:
            raise ValueError(f"there is no Signal Fire named {name}")
        return f"Put out this Signal Fire?\n  {name}", lambda: book.forget(Fire, name)
    if "save_spell" in move:
        spell = Spell(name=move["save_spell"], words=move.get("words", ""))
        return f"Save this spell?\n  /{spell.name}: {spell.words}", lambda: book.save(spell)
    fire = Fire(name=move["light_fire"], **{key: move.get(key, "") for key in ("when", "spell", "health", "remind", "chat", "watch")})
    if fire.watch:
        target(home, fire.watch)
    if fire.once and fire.at <= datetime.now().astimezone():
        raise ValueError(f"{fire.when} has already passed")
    if fire.spell and fire.spell not in book.spells():
        raise ValueError(f"there is no spell named {fire.spell}; save it first")
    if fire.health and fire.health not in {app.name for app in home.grimoire.apps()}:
        raise ValueError(f"there is no app named {fire.health}")
    return (f"Light this Signal Fire?\n  {fire.name}: {fire.does()}, {fire.when}{', once' if fire.once else ''}\n"
            "  It runs with nobody watching, so it cannot write."), lambda: book.save(fire)
