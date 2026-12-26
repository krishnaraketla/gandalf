"""The events in a calendar file, and what was left out of it."""

from collections import Counter, defaultdict

from ..event import Event
from .entry import made, moments
from .unpack import calendars


def read(data: bytes) -> tuple[list[Event], Counter]:
    """The events, and what was left out, counted by why."""
    found, events, moved = calendars(data), {}, defaultdict(list)
    entries = [entry for calendar in found for entry in calendar.walk("VEVENT")]
    left = Counter({"to-do": sum(len(calendar.walk("VTODO")) for calendar in found)})
    for entry in entries:
        if "RECURRENCE-ID" in entry:  # one day of a repeating event, changed or cancelled alone
            moved[entry.get("UID")].append(entry["RECURRENCE-ID"].dt)
    for entry in entries:
        if entry.get("STATUS", "").upper() == "CANCELLED":
            left["cancelled"] += "RECURRENCE-ID" not in entry
            continue
        try:
            event = made(entry, moved[entry.get("UID")])
            events[event.name] = event
            left["extra day of a repeating event"] += len(moments(entry, "RDATE"))
        except (ValueError, KeyError, AttributeError, TypeError, OverflowError):  # one bad entry does not lose the rest
            left["not understood"] += 1
    return [*events.values()], +left


def told(events: list[Event], left: Counter) -> str:
    """What a file holds, in a line, before it is brought in."""
    starts, repeating = sorted({event.start[:10] for event in events}), sum(bool(event.repeats) for event in events)
    said = f"{len(events)} event{'' if len(events) == 1 else 's'}"
    said += f", starting {' to '.join(dict.fromkeys((starts[0], starts[-1])))}" if starts else ""
    said += f"; {repeating} repeating" if repeating else ""
    return said + (f". Left out: {', '.join(f'{number} {why}' for why, number in left.items())}" if left else "") + "."
