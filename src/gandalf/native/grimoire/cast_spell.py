from typing import Annotated

from .. import Kit, rune


@rune("read")
async def cast_spell(kit: Kit, name: Annotated[str, "the spell's name, without the /"]) -> str:
    """Cast a saved spell: you are given its words to carry out now, as if the user had said them."""
    spell = kit.home.spellbook.spells()[name.lstrip("/")]
    return f"Carry out the spell /{spell.name} now: {spell.words}"
