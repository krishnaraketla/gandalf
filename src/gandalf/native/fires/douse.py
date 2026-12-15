from typing import Annotated

from ...agent.keeping import keep
from .. import Kit, rune


@rune("asks")
async def douse(kit: Kit, name: Annotated[str, "the fire's name"]) -> str:
    """Douse a Signal Fire, so it no longer burns."""
    return await keep({"put_out": name}, kit.home, kit.door)
