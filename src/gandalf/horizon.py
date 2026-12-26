"""The Horizon: Gandalf's calendar. Each event is a file of its own. A repeating event is kept once, and its days are
worked out when they are looked at; a day of it can be done or cancelled alone. Times are local, as the user says them."""

import re
import secrets
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, StringConstraints, model_validator

from .names import PLAIN
from .spellbook import TIME

DAY = r"\d{4}-\d\d-\d\d"
HOUR, ONE = timedelta(hours=1), timedelta(days=1)
LONGEST = 400  # the most days that may be looked at in one go
FAR = 1500     # how many days on to look for a repeating event's next day: past a leap day
REPEATS = {    # whether an event first held on one day is held again on another
    "daily": lambda first, day: True,
    "weekdays": lambda first, day: day.weekday() < 5,
    "weekly": lambda first, day: (day - first).days % 7 == 0,
    "monthly": lambda first, day: day.day == first.day,
    "yearly": lambda first, day: (day.month, day.day) == (first.month, first.day),
}
OLD_SCROLLS = ("soon", "ahead")  # where the Chronicle kept events before there was a calendar
OLD_NOTE = re.compile(rf"- ({DAY})( \(unconfirmed[^)]*\))?: (.*?)( \(done\))?")


class Event(BaseModel):
    id: Annotated[str, StringConstraints(pattern=f"^{PLAIN}$")]
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    start: str          # "2026-12-28 10:00", or "2026-12-28" for all day
    end: str = ""       # written as start is; empty when nobody said
    where: str = ""
    notes: str = ""
    repeats: str = ""   # empty, or one of REPEATS
    until: str = ""     # the last day a repeating event may fall on
    unconfirmed: bool = False  # written after outside content was read, until the user agrees
    done: list[str] = []       # the days of it that are done
    skipped: list[str] = []    # the days of a repeating event that are cancelled

    @model_validator(mode="after")
    def makes_sense(self):
        self.title, self.where = " ".join(self.title.split()), " ".join(self.where.split())  # one line each
        self.start, self.end = moment(self.start), moment(self.end)
        if re.fullmatch(TIME, self.end):  # only the hour was said: the same day
            self.end = f"{self.start[:10]} {self.end}"
        for when in filter(None, (self.start, self.end, self.until)):
            if not re.fullmatch(rf"{DAY}( {TIME})?", when):
                raise ValueError(f"a time must look like 2026-12-28 10:00, or 2026-12-28 for all day, not {when!r}")
            date.fromisoformat(when[:10])  # a day that does not exist, such as 2026-02-30, is a ValueError
        if not self.start:
            raise ValueError("an event needs the day it starts")
        if self.end and len(self.end) != len(self.start):
            raise ValueError("start and end must both have a time, or both be days")
        if self.end and self.end < self.start:
            raise ValueError("an event cannot end before it starts")
        if self.repeats and self.repeats not in REPEATS:
            raise ValueError(f"repeats must be one of {', '.join(REPEATS)}, not {self.repeats!r}")
        if self.until and (not self.repeats or self.until[:10] < self.start[:10]):
            raise ValueError("until is the last day of a repeating event, on or after its start")
        self.until = self.until[:10]
        return self

    @property
    def first(self) -> date:
        return date.fromisoformat(self.start[:10])

    @property
    def span(self) -> timedelta:
        """How many days after its first day it ends."""
        return date.fromisoformat((self.end or self.start)[:10]) - self.first

    def falls(self, day: date) -> bool:
        """Whether it begins on this day."""
        if not self.repeats:
            return day == self.first
        return (day >= self.first and (not self.until or str(day) <= self.until)
                and str(day) not in self.skipped and REPEATS[self.repeats](self.first, day))

    def on(self, day: date) -> dict:
        """The event as it is held beginning on this day."""
        return {**self.model_dump(exclude={"done", "skipped"}), "on": str(day), "done": str(day) in self.done,
                "first": self.start, "last": self.end,  # as the whole event is kept, for editing it
                "start": f"{day}{self.start[10:]}", "end": self.end and f"{day + self.span}{self.end[10:]}"}

    def next(self, today: date) -> dict | None:
        """The nearest time it is held that is neither over nor done."""
        begin = max(today - self.span, self.first)
        for day in days(begin, begin + ONE * FAR) if self.repeats else [self.first]:
            if self.until and str(day) > self.until:
                return None
            if day + self.span >= today and self.falls(day) and str(day) not in self.done:
                return self.on(day)


def moment(said: str) -> str:
    return " ".join(said.replace("T", " ").split())


def hours(item: dict) -> tuple[datetime, datetime]:
    """When a timed event begins and ends; an hour is allowed for one whose end nobody said."""
    start = datetime.fromisoformat(item["start"])
    return start, datetime.fromisoformat(item["end"]) if item["end"] else start + HOUR


def line(item: dict) -> str:
    """An event in one line, for Gandalf to read and the user to approve."""
    day = date.fromisoformat(item["on"])
    end = item["end"].removeprefix(f"{day} ")
    said = [f"{day:%a} {item['start']}{f' to {end}' if end else ''}{'' if len(item['start']) > 10 else ', all day'}", item["title"]]
    said += [f"at {item['where']}"] if item["where"] else []
    said += [f"{item['repeats']}{' until ' + item['until'] if item['until'] else ''}"] if item["repeats"] else []
    said += [mark for mark in ("done", "unconfirmed") if item[mark]]
    said += [f"notes: {' '.join(item['notes'].split())}"] if item["notes"] else []
    return f"{item['id']}: {'; '.join(said)}"


class Horizon:
    def __init__(self, root: Path):
        self.root = Path(root)

    def events(self) -> list[Event]:
        return [Event(**yaml.safe_load(file.read_text())) for file in sorted(self.root.glob("*.yaml"))]

    def get(self, id: str) -> Event:
        file = self.root / f"{id}.yaml"
        if not re.fullmatch(PLAIN, id) or not file.exists():
            raise ValueError(f"there is no event {id!r} on the Horizon")
        return Event(**yaml.safe_load(file.read_text()))

    def add(self, **said) -> Event:
        return self._keep(Event(id=f"e{secrets.token_hex(3)}", **said))

    def change(self, id: str, **said) -> Event:
        """Changes what is given and leaves the rest. A new start with no new end keeps how long the event is."""
        event = self.get(id)
        if "start" in said and "end" not in said and event.end:
            said["end"] = self._moved(event, moment(said["start"]))
        return self._keep(Event(**{**event.model_dump(), **said}))

    def cancel(self, id: str, day: str = "") -> None:
        """Takes an event off the calendar, or only one day of a repeating one."""
        event = self.get(id)
        if day and event.repeats:
            self._keep(event.model_copy(update={"skipped": sorted({*event.skipped, self._held(event, day)})}))
        else:
            (self.root / f"{id}.yaml").unlink()

    def mark(self, id: str, day: str = "", done: bool = True) -> str:
        """Marks a day of an event done, or not done after all. With no day given, the next one. Returns the day."""
        event = self.get(id)
        if not day:
            day = (event.next(date.today()) or {"on": str(event.first)})["on"]
        self._held(event, day)
        self._keep(event.model_copy(update={"done": sorted({*event.done, day} if done else {*event.done} - {day})}))
        return day

    def between(self, first: date, last: date) -> list[dict]:
        """Every event held on any of these days, in order. One that began earlier and is still going counts."""
        if (last - first).days > LONGEST:
            raise ValueError(f"look at {LONGEST} days at most")
        return sorted((event.on(day) for event in self.events() for day in days(first - event.span, last) if event.falls(day)), key=order)

    def upcoming(self) -> list[dict]:
        """Every event still to come, once each, at the next time it is held."""
        today = date.today()
        return sorted(filter(None, (event.next(today) for event in self.events())), key=order)

    def clashes(self, event: Event) -> list[dict]:
        """The other timed events that overlap this one the next time it is held."""
        held = event.next(date.today())
        if not held or len(held["start"]) == 10:
            return []
        start, end = hours(held)
        others = [item for item in self.between(start.date(), end.date())
                  if item["id"] != event.id and len(item["start"]) > 10 and not item["done"]]
        return [item for item in others if hours(item)[0] < end and start < hours(item)[1]]

    def adopt(self, scrolls: Path) -> None:
        """Brings in the events an older home kept as notes in its Chronicle. The scrolls are set aside, not deleted."""
        for file in (scrolls / f"{name}.md" for name in OLD_SCROLLS):
            if not file.exists():
                continue
            for day, doubt, title, done in (found.groups() for found in map(OLD_NOTE.fullmatch, file.read_text().splitlines()) if found):
                self.add(title=title, start=day, unconfirmed=bool(doubt), done=[day] if done else [])
            file.rename(file.with_suffix(".moved"))

    @staticmethod
    def _held(event: Event, day: str) -> str:
        if not re.fullmatch(DAY, day) or not event.falls(date.fromisoformat(day)):
            raise ValueError(f"{event.title} does not begin on {day!r}")
        return day

    @staticmethod
    def _moved(event: Event, start: str) -> str:
        """The end that keeps the event as long as it was. A timed event made all day, or the reverse, has no end to keep."""
        if len(start) != len(event.start):
            return ""
        end = datetime.fromisoformat(start) + (datetime.fromisoformat(event.end) - datetime.fromisoformat(event.start))
        return end.strftime("%Y-%m-%d %H:%M")[:len(start)]

    def _keep(self, event: Event) -> Event:
        self.root.mkdir(parents=True, exist_ok=True)
        fresh = self.root / f"{event.id}.new"
        fresh.write_text(yaml.safe_dump(event.model_dump(), sort_keys=False, allow_unicode=True))
        fresh.replace(self.root / f"{event.id}.yaml")  # whole or not at all
        return event


def days(first: date, last: date) -> Iterator[date]:
    return (first + ONE * number for number in range((last - first).days + 1))


def order(item: dict) -> tuple[str, str]:
    return item["start"], item["title"]
