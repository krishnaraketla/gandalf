from typing import Annotated

from .. import Kit, rune
from . import REFUSED, allowed, shown


@rune("keep")
async def done(kit: Kit, event: Annotated[str, "the event's id, such as e3f2a1"],
               day: Annotated[str, "for a repeating event, the day that is done, as YYYY-MM-DD; empty for the next one"]) -> str:
    """Mark an event or task on the Horizon as done. It stays on the calendar, struck through."""
    held = kit.home.horizon.get(event)
    if not await allowed(kit, f"Mark this event done?\n  {shown(held)}"):
        return REFUSED
    day = kit.home.horizon.mark(event, day)
    kit.home.record.note("horizon", did="done", id=event)
    return f"Marked {held.title} on {day} as done."
