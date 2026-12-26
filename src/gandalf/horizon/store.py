"""Where the events are kept: a file each, read again only once it has changed."""

import re
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import yaml

from ..names import PLAIN
from .event import DAY, Event, parsed

LONGEST = 400  # the most days that may be looked at in one go
LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)  # the quick one, where it is built


class Horizon:
    def __init__(self, root: Path):
        self.root = Path(root)

    def events(self) -> list[Event]:
        return [kept(file, file.stat().st_mtime_ns) for file in sorted(self.root.glob("*.yaml"))]

    def get(self, id: str) -> Event:
        file = self.root / f"{id}.yaml"
        if not re.fullmatch(PLAIN, id) or not file.exists():
            raise ValueError(f"there is no event {id!r} on the Horizon")
        return kept(file, file.stat().st_mtime_ns)

    def keep(self, event: Event, **changed) -> Event:
        event = event.model_copy(update=changed)
        self.root.mkdir(parents=True, exist_ok=True)
        fresh = self.root / f"{event.id}.new"
        fresh.write_text(yaml.safe_dump(event.model_dump(), sort_keys=False, allow_unicode=True))
        fresh.replace(self.root / f"{event.id}.yaml")  # whole or not at all
        return event

    def add(self, **said) -> Event:
        return self.keep(Event(**said))

    def change(self, id: str, **said) -> Event:
        """Changes what is given and leaves the rest. A new start with no new end keeps how long the event is."""
        event = self.get(id)
        if "start" in said:
            said.setdefault("end", event.moved(said["start"].strip()))
        return self.keep(Event(**{**event.model_dump(), **said}))

    def cancel(self, id: str, day: str = "") -> None:
        """Takes an event off the calendar, or only one day of a repeating one."""
        event = self.get(id)
        if day and event.repeats:
            self.keep(event, skipped=sorted({*event.skipped, begins(event, day)}))
        else:
            (self.root / f"{id}.yaml").unlink()

    def mark(self, id: str, day: str = "", done: bool = True) -> str:
        """Marks a day of an event done, or not done after all. With no day given, the next one. Returns the day."""
        event = self.get(id)
        day = begins(event, day or (event.next(date.today()) or {"on": str(event.first)})["on"])
        self.keep(event, done=sorted({*event.done, day} if done else {*event.done} - {day}))
        return day

    def between(self, first: date, last: date) -> list[dict]:
        """Every event held on any of these days, in order. One that began earlier and is still going counts."""
        if (last - first).days > LONGEST:
            raise ValueError(f"look at {LONGEST} days at most")
        return in_order(item for event in self.events() for item in event.between(first, last))

    def upcoming(self) -> list[dict]:
        """Every event still to come, once each, at the next time it is held."""
        return in_order(filter(None, (event.next(date.today()) for event in self.events())))

    def clashes(self, event: Event) -> list[dict]:
        """The other timed events that overlap this one the next time it is held."""
        held = event.next(date.today())
        if not held or len(held["start"]) == 10:
            return []
        others = self.between(parsed(held["start"]).date(), parsed(ends(held)).date())
        return [item for item in others if item["id"] != event.id and len(item["start"]) > 10 and not item["done"]
                and item["start"] < ends(held) and held["start"] < ends(item)]


@lru_cache(maxsize=20_000)
def kept(file: Path, changed: int) -> Event:
    return Event(**yaml.load(file.read_text(), LOADER))


def ends(item: dict) -> str:
    """When a timed event ends; an hour on for one whose end nobody said."""
    return item["end"] or str(parsed(item["start"]) + timedelta(hours=1))[:16]


def in_order(items) -> list[dict]:
    return sorted(items, key=lambda item: (item["start"], item["title"]))


def begins(event: Event, day: str) -> str:
    if not re.fullmatch(DAY, day) or not any(event.days(date.fromisoformat(day), date.fromisoformat(day))):
        raise ValueError(f"{event.title} does not begin on {day!r}")
    return day
