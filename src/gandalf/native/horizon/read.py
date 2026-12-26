from typing import Annotated

from .. import Kit, rune
from . import shown


@rune("read")
async def read(kit: Kit, event: Annotated[str, "the event's id, such as e3f2a1"]) -> str:
    """Read one event on the Horizon with the whole of its notes, such as the link to a call."""
    held = kit.home.horizon.get(event)
    return f"{shown(held)}\n\nNotes:\n{held.notes or '(none)'}"
