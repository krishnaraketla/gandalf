from typing import Annotated

from ...horizon.ical import read, take, told
from .. import Kit, rune
from ..files import place
from . import REFUSED


@rune("asks")  # the card shows what the file holds
async def bring_in(kit: Kit, path: Annotated[str, "the calendar file's path in the workspace, such as work.ics"]) -> str:
    """Bring a calendar the user exported from Google, Apple, Outlook or another app (.ics, or Google's .zip) onto the Horizon.
    Bringing in a newer export of the same calendar updates what is there instead of adding it twice."""
    events, left = read(place(kit, path).read_bytes())
    if not events:
        return f"Not done: {path} holds no events."
    if not await kit.door.approve(f"Bring this calendar onto the Horizon?\n  {path}: {told(events, left)}"):
        return REFUSED
    count = take(kit.home.horizon, events)
    kit.home.record.note("horizon", did="brought in", **count)
    return f"Brought in {told(events, left)} {count['new']} new, {count['changed']} updated."
