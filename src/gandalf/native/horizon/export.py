from typing import Annotated

from ...horizon.ical import write
from .. import Kit, rune
from ..files import fresh, made


@rune("write")
async def export(kit: Kit, path: Annotated[str, "where to keep it in your workspace, such as horizon.ics; empty for a new name"]) -> str:
    """Make a calendar file (.ics) of the whole Horizon, which Google Calendar, Apple Calendar and Outlook can import."""
    where, events = fresh(kit, path, "calendars", ".ics"), kit.home.horizon.events()
    where.write_bytes(write(events))
    return f"Made a calendar file of {len(events)} events {made(kit, where)}"
