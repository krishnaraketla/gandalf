from typing import Annotated

from ...agent.keeping import keep
from .. import Kit, rune


@rune("asks")
async def save_spell(kit: Kit, name: Annotated[str, "a short plain name, such as morning_mail"],
                     words: Annotated[str, "the request, written to stand alone"]) -> str:
    """Save a spell: a request the user can repeat by saying /name, and that a Signal Fire can cast."""
    return await keep({"save_spell": name, "words": words}, kit.home, kit.door)
