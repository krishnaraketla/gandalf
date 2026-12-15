from .. import Kit, rune


@rune("read")
async def list_spells(kit: Kit) -> str:
    """List the user's saved spells and what each one says."""
    return "\n".join(f"/{spell.name}: {spell.words}" for spell in kit.home.spellbook.spells().values()) or "No spells are saved."
