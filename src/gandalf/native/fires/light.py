from typing import Annotated

from ...agent.keeping import keep
from .. import Kit, rune


@rune("asks")  # the card says what the fire does and that it runs with nobody watching
async def light(kit: Kit, name: Annotated[str, "a short plain name, such as mornings"],
                when: Annotated[str, "a daily time such as 07:30, an interval such as every 6h, or one moment such as 2026-12-15 17:00"],
                spell: Annotated[str, "a saved spell to cast; or empty"],
                remind: Annotated[str, "words to pass to the user at that time; or empty"],
                health: Annotated[str, "an app whose runes to re-prove; or empty"]) -> str:
    """Light a Signal Fire: cast a saved spell, remind the user, or re-prove an app's runes, on a
    schedule or once. Give exactly one of spell, remind and health."""
    return await keep({"light_fire": name, "when": when, "spell": spell, "remind": remind, "health": health,
                       "chat": kit.door.chat or ""}, kit.home, kit.door)
