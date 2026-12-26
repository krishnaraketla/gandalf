"""The Horizon as a calendar file. What is done has no place in the format, and is left out."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from icalendar import Calendar
from icalendar import Event as Entry
from icalendar.prop import vRecur

from ..event import ONE, Event, parsed
from ..repeats import WORDS
from .clock import home_zone


def write(events: list[Event]) -> bytes:
    calendar = Calendar()
    calendar.add("PRODID", "-//Gandalf//Horizon//EN")
    calendar.add("VERSION", "2.0")
    for event in events:
        calendar.add_component(entry(event))
    calendar.add_missing_timezones()
    return calendar.to_ical()


def entry(event: Event) -> Entry:
    made, whole, zone = Entry(), len(event.start) == 10, event.zone or home_zone()

    def at(said: str):
        return parsed(said).date() if whole else parsed(said).replace(tzinfo=ZoneInfo(zone) if zone else None)

    fields = {"UID": event.name, "DTSTAMP": datetime.now(UTC), "SUMMARY": event.title, "DTSTART": at(event.start),
              "DTEND": at(event.end or event.start) + ONE if whole else event.end and at(event.end),
              "LOCATION": event.where, "DESCRIPTION": event.notes, "STATUS": event.unconfirmed and "TENTATIVE"}
    if event.repeats:
        fields["RRULE"] = rule = vRecur.from_ical(WORDS.get(event.repeats, event.repeats))
        fields["EXDATE"] = [at(day + event.start[10:]) for day in event.skipped]
        if event.until and "COUNT" not in rule:
            night = at(f"{event.until} 23:59")
            rule["UNTIL"] = [night.astimezone(UTC) if zone and not whole else night]
    for name, value in fields.items():
        if value:
            made.add(name, value)
    return made
