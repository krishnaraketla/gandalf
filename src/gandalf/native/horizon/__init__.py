"""horizon: Gandalf's own calendar. Adding, changing and ticking off what the user asked for happens at once; cancelling asks.
Outside content in the chat may have put the idea there: then a new event is marked unconfirmed, and a change asks first."""

from datetime import date

from ...horizon import Event, line
from .. import Kit

REPEATS = ("daily, weekdays, weekly, monthly or yearly; or, when none of them fits, an iCalendar rule, such as "
           "FREQ=WEEKLY;INTERVAL=2;BYDAY=MO,WE for every other Monday and Wednesday, or FREQ=MONTHLY;BYDAY=2TU for the second Tuesday")
REFUSED = "Not done: the user did not approve it."


def shown(event: Event) -> str:
    """The event in a line, at the next time it is held."""
    return line(event.next(date.today()) or event.on(event.first))


async def allowed(kit: Kit, question: str) -> bool:
    """A change to what is already on the calendar asks only when it may not be the user's own idea."""
    return not (kit.door.heard or kit.door.away) or await kit.door.approve(question)


def noted(kit: Kit, did: str, event: Event) -> str:
    """The Record keeps what was done to which event, never its words. Returns the event as it now stands, and what it overlaps."""
    kit.home.record.note("horizon", did=did, id=event.id)
    clashes = kit.home.horizon.clashes(event)
    return f"{did.capitalize()}. {shown(event)}" + ("\nIt overlaps:\n" + "\n".join(map(line, clashes)) if clashes else "")
