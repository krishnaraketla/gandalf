from typing import Annotated

from .. import Kit, rune
from . import REFUSED, REPEATS, allowed, noted, shown

LEAVE = "empty to leave it as it is"


@rune("keep")
async def change(kit: Kit, event: Annotated[str, "the event's id, such as e3f2a1"],
                 title: Annotated[str, f"a new title; {LEAVE}"],
                 start: Annotated[str, f"a new start, as 2026-12-28 10:00 or 2026-12-28; {LEAVE}. The end moves with it"],
                 end: Annotated[str, f"a new end, written as start is; {LEAVE}"],
                 where: Annotated[str, f"a new place, or none to clear it; {LEAVE}"],
                 notes: Annotated[str, f"new notes, or none to clear them; {LEAVE}"],
                 repeats: Annotated[str, f"{REPEATS}; or none to stop it repeating; {LEAVE}"],
                 until: Annotated[str, f"a new last day for a repeating event, or none for no last day; {LEAVE}"]) -> str:
    """Change or move an event on the Horizon. A repeating event changes on every day it is held. Changing an unconfirmed
    event confirms it. One on the clock of another time zone is changed in the times of that clock. To only confirm it, give the event and nothing else."""
    given = {"title": title, "start": start, "end": end, "where": where, "notes": notes, "repeats": repeats, "until": until}
    given = {name: "" if value.lower() == "none" else value for name, value in given.items() if value}
    now = shown(kit.home.horizon.get(event))
    asked = "\n".join(f"  {name}: {value or '(cleared)'}" for name, value in given.items()) or "  confirm it as it is"
    if not await allowed(kit, f"Change this event?\n  {now}\n{asked}"):
        return REFUSED
    return noted(kit, "changed", kit.home.horizon.change(event, **given, unconfirmed=False))
