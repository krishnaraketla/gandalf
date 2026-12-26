from typing import Annotated

from .. import Kit, rune
from . import REFUSED, shown


@rune("asks")  # the card shows the event itself
async def cancel(kit: Kit, event: Annotated[str, "the event's id, such as e3f2a1"],
                 day: Annotated[str, "for only one day of a repeating event, that day as YYYY-MM-DD; empty to cancel it altogether"]) -> str:
    """Take an event off the Horizon, or only one day of a repeating event."""
    held = kit.home.horizon.get(event)
    if not await kit.door.approve(f"Cancel this event{f' on {day} only' if day and held.repeats else ''}?\n  {shown(held)}"):
        return REFUSED
    kit.home.horizon.cancel(event, day)
    kit.home.record.note("horizon", did="cancelled", id=event)
    return f"Cancelled {held.title}{f' on {day}' if day else ''}."
