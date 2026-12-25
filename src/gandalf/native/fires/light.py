from typing import Annotated

from ...agent.keeping import keep
from .. import Kit, rune


@rune("keep")  # the user asked for the fire, so it is lit without a second yes
async def light(kit: Kit, name: Annotated[str, "a short plain name, such as mornings"],
                when: Annotated[str, "a daily time such as 07:30, an interval such as every 6h, or one moment such as 2026-12-15 17:00"],
                spell: Annotated[str, "a saved spell to cast; or empty"],
                remind: Annotated[str, "words to say when the fire goes off, written for that moment, such as Start getting ready for the movie; or empty"],
                health: Annotated[str, "an app whose runes to re-prove; or empty"]) -> str:
    """Light a Signal Fire: cast a saved spell, remind the user, or re-prove an app's runes, on a
    schedule or once. Give exactly one of spell, remind and health. remind is said when the fire
    goes off, so write it for that moment."""
    return await keep({"light_fire": name, "when": when, "spell": spell, "remind": remind, "health": health,
                       "chat": kit.door.chat or ""}, kit.home, kit.door)
