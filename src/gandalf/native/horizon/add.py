from typing import Annotated

from .. import Kit, rune
from . import noted


@rune("keep")
async def add(kit: Kit, title: Annotated[str, "what it is, in a few words, such as Dentist"],
              start: Annotated[str, "when it starts: 2026-12-28 10:00, or 2026-12-28 for all day or when no time is known"],
              end: Annotated[str, "when it ends, written as start is; empty if the user did not say"],
              where: Annotated[str, "the place; or empty"],
              notes: Annotated[str, "anything else worth keeping with it; or empty"],
              repeats: Annotated[str, "daily, weekdays, weekly, monthly or yearly; empty if it happens once"],
              until: Annotated[str, "the last day a repeating event may fall on, as YYYY-MM-DD; or empty"]) -> str:
    """Put an event, or a task with a day, on the Horizon, your calendar for the user. Tells you of any event it overlaps."""
    event = kit.home.horizon.add(title=title, start=start, end=end, where=where, notes=notes, repeats=repeats, until=until,
                                 unconfirmed=kit.door.heard)
    return noted(kit, "added", event)
