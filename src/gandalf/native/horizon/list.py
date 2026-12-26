from datetime import date, timedelta
from typing import Annotated

from ...horizon import line
from .. import Kit, rune


@rune("read")
async def list(kit: Kit, start: Annotated[str, "the first day to look at, as YYYY-MM-DD; empty for today"],
               end: Annotated[str, "the last day to look at, as YYYY-MM-DD; empty for 30 days from the first"],
               words: Annotated[str, "only events holding these words; empty for all"]) -> str:
    """Look at the Horizon between two days, past or to come: every event with its id, and each day a repeating one is held.
    Use it to find an event, to see what a day holds, or to find a free time."""
    first = date.fromisoformat(start) if start else date.today()
    last = date.fromisoformat(end) if end else first + timedelta(days=30)
    return "\n".join(said for item in kit.home.horizon.between(first, last)
                     if words.lower() in (said := line(item)).lower()) or f"Nothing on the Horizon from {first} to {last}{f' holds {words!r}' if words else ''}."
