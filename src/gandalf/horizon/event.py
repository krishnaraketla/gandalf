"""One event, and the days it is held on."""

import re
import secrets
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from typing import Annotated
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, StringConstraints, model_validator

from ..names import PLAIN
from ..spellbook import TIME
from .repeats import held, tidy

DAY = r"\d{4}-\d\d-\d\d"
ONE = timedelta(days=1)
FAR = ONE * 4000  # how far on to look for a repeating event's next day: past ten years
parsed = datetime.fromisoformat


class Event(BaseModel):
    id: Annotated[str, StringConstraints(pattern=f"^{PLAIN}$")] = Field(default_factory=lambda: f"e{secrets.token_hex(4)}")
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    start: str          # "2026-12-28 10:00", or "2026-12-28" for all day
    end: str = ""       # written as start is; empty when nobody said
    where: str = ""
    notes: str = ""
    repeats: str = ""   # empty, a plain word such as weekly, or an iCalendar rule: see repeats.py
    until: str = ""     # the last day a repeating event may fall on
    zone: str = ""      # the zone whose clock its times are on, such as Asia/Kolkata; empty for the clock here
    uid: str = ""       # its name in the calendar it was brought in from
    unconfirmed: bool = False  # written after outside content was read, until the user agrees
    done: list[str] = []       # the days of it that are done
    skipped: list[str] = []    # the days of a repeating event that are cancelled

    @model_validator(mode="after")
    def makes_sense(self):
        self.title, self.where = " ".join(self.title.split()), " ".join(self.where.split())
        self.start, self.end, self.until = self.start.strip().replace("T", " "), self.end.strip().replace("T", " "), self.until[:10]
        if re.fullmatch(TIME, self.end):  # only the hour was said: the same day
            self.end = f"{self.start[:10]} {self.end}"
        for when in filter(None, (self.start, self.end, self.until)):
            if not re.fullmatch(rf"{DAY}( {TIME})?", when):
                raise ValueError(f"a time must look like 2026-12-28 10:00, or 2026-12-28 for all day, not {when!r}")
            parsed(when)  # a day that does not exist, such as 2026-02-30, is a ValueError
        for wrong, why in (
            (not self.start, "an event needs the day it starts"),
            (self.end and len(self.end) != len(self.start), "start and end must both have a time, or both be days"),
            (self.end and self.end < self.start, "an event cannot end before it starts"),
            (self.until and not (self.repeats and self.until >= self.start[:10]), "until is the last day of a repeating event, on or after its start"),
        ):
            if wrong:
                raise ValueError(why)
        self.repeats = self.repeats and tidy(self.repeats, self.first)
        return self

    @property
    def first(self) -> date:
        return parsed(self.start).date()

    @property
    def span(self) -> timedelta:
        return parsed(self.end or self.start).date() - self.first

    @property
    def name(self) -> str:
        """What it is called in a calendar file, the same each time."""
        return self.uid or f"{self.id}@gandalf"

    def days(self, begin: date, end: date) -> Iterator[date]:
        """The days it begins on between two days, on its own clock."""
        if not self.repeats:
            return iter([self.first] if begin <= self.first <= end else [])
        last = min(end, date.fromisoformat(self.until)) if self.until else end
        return (day for day in held(self.repeats, self.first, begin, last) if str(day) not in self.skipped)

    def on(self, day: date) -> dict:
        """The event as it is held beginning on this day, by the clock here. first and last are its times as they are kept."""
        return {**self.model_dump(exclude={"done", "skipped"}), "on": str(day), "done": str(day) in self.done, "first": self.start, "last": self.end,
                "start": self.here(f"{day}{self.start[10:]}"), "end": self.end and self.here(f"{day + self.span}{self.end[10:]}")}

    def here(self, said: str) -> str:
        return str(parsed(said).replace(tzinfo=ZoneInfo(self.zone)).astimezone())[:16] if self.zone else said

    def between(self, first: date, last: date) -> Iterator[dict]:
        """Each time it is held on any of these days. A day more is looked at on both sides: its clock may be on another day."""
        items = map(self.on, self.days(first - self.span - ONE, last + ONE))
        return (item for item in items if item["start"][:10] <= str(last) and (item["end"] or item["start"])[:10] >= str(first))

    def next(self, today: date) -> dict | None:
        """The nearest time it is held that is neither over nor done."""
        return next((item for item in self.between(today, max(today, self.first) + FAR) if not item["done"]), None)

    def moved(self, start: str) -> str:
        """The end that keeps it as long as it was. One made all day, or no longer all day, has no end to keep."""
        same = self.end and len(start) == len(self.start)
        return str(parsed(start) + (parsed(self.end) - parsed(self.start)))[:len(start)] if same else ""
