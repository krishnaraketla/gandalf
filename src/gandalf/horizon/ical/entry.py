"""One entry of a calendar file, as an event of ours."""

import html
import re
from datetime import datetime

from icalendar import Event as Entry

from ..event import ONE, Event, parsed
from .clock import elsewhere, wall

BREAK = re.compile(r"<br\s*/?>|</(?:p|div|li)>", re.I)
TAG = re.compile(r"</?(?:a|b|br|div|h\d|html-blob|i|li|ol|p|span|strong|u|ul)\b[^>]*>", re.I)


def made(entry: Entry, moved: list) -> Event:
    """moved: the days of it that the file holds, or cancels, as entries of their own."""
    start, end, alone = entry["DTSTART"].dt, entry.end, "RECURRENCE-ID" in entry
    if entry.get("X-MICROSOFT-CDO-ALLDAYEVENT", "").upper() == "TRUE" and isinstance(start, datetime):
        start, end = start.date(), end.date()
    timed, rule = isinstance(start, datetime), entry.get("RRULE")
    zone = elsewhere(start) if rule and timed else ""
    said = {"start": wall(start, zone), "end": wall(end if timed else end - ONE, zone)}  # a file gives the day after a whole day's last
    if said["end"] <= said["start"]:
        said["end"] = ""
    if rule:
        if not zone and said["start"][:10] != str(start)[:10]:
            raise ValueError("it repeats on the days of a time zone nobody can name")
        away = [*moments(entry, "EXDATE"), *([] if alone else moved)]
        said["repeats"] = ";".join(part for part in rule.to_ical().decode().split(";") if not part.startswith("UNTIL="))
        said["skipped"] = sorted({(wall(day, zone) if timed else str(day))[:10] for day in away})
        said["until"] = last_day(wall(rule["UNTIL"][0], zone), said["start"]) if "UNTIL" in rule else ""
    title = entry.get("SUMMARY", "").strip() or "(no title)"
    uid = (entry.get("UID") or f"{said['start']} {title}") + (f"/{wall(entry['RECURRENCE-ID'].dt)}" if alone else "")
    return Event(uid=uid, title=title, where=entry.get("LOCATION", ""), notes=plain(entry.get("DESCRIPTION", "")), zone=zone, **said)


def moments(entry: Entry, name: str) -> list:
    """The days a field lists. A file may give the field once, many times, or not at all."""
    given = entry.get(name, [])
    return [each.dt for some in (given if isinstance(given, list) else [given]) for each in some.dts]


def last_day(until: str, start: str) -> str:
    """The last day a rule allows. One that ends earlier in the day than the event starts does not allow that day."""
    early = len(until) == len(start) == 16 and until[11:] < start[11:]
    return str(parsed(until) - ONE)[:10] if early else until[:10]


def plain(notes: str) -> str:
    """Notes as text: Google writes some as HTML."""
    return (html.unescape(TAG.sub("", BREAK.sub("\n", notes))) if TAG.search(notes) else notes).strip()
