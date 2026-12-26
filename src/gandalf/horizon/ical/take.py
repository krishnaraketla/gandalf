"""Puts the events of a calendar file on the Horizon."""

from ..event import Event
from ..store import Horizon


def take(horizon: Horizon, events: list[Event]) -> dict[str, int]:
    """One that was brought in before is brought up to date, and keeps the days marked done or cancelled here."""
    mine, count = {event.name: event for event in horizon.events()}, {"new": 0, "changed": 0}
    for event in events:
        if old := mine.get(event.name):
            event = event.model_copy(update={"id": old.id, "uid": old.uid, "done": old.done, "skipped": sorted({*old.skipped, *event.skipped})})
        if event != old:
            horizon.keep(event)
            count["changed" if old else "new"] += 1
    return count
