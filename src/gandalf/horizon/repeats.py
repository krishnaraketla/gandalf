"""How an event repeats: one of a few plain words, or an iCalendar rule (RRULE), which is how Google, Apple and Outlook say it."""

import re
from collections.abc import Iterator
from datetime import date, datetime, time
from functools import lru_cache
from itertools import islice

from dateutil.rrule import rrule, rrulestr

WORDS = {"daily": "FREQ=DAILY", "weekdays": "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR", "weekly": "FREQ=WEEKLY",
         "monthly": "FREQ=MONTHLY", "yearly": "FREQ=YEARLY"}
WRONG = re.compile(r"HOUR|MINUTE|SECOND|INTERVAL=0")  # an event is held once a day at most
ENOUGH = 400  # days held alike before a rule and a word are the same: past a year of them


@lru_cache(maxsize=4096)
def worked_out(repeats: str, first: date) -> rrule:
    return rrulestr(WORDS.get(repeats, repeats), dtstart=datetime.combine(first, time.min), cache=True)


def tidy(said: str, first: date) -> str:
    """The plain word when one says it all, or the rule. What cannot be held is a ValueError."""
    if said.lower() in WORDS:
        return said.lower()
    rule = said.upper().removeprefix("RRULE:").strip("; ")
    try:
        if WRONG.search(rule):
            raise ValueError
        days = worked_out(rule, first)
    except ValueError:
        raise ValueError(f"repeats must be one of {', '.join(WORDS)}, or an iCalendar rule such as FREQ=WEEKLY;INTERVAL=2;BYDAY=MO,WE, not {said!r}") from None
    alike = (word for word in WORDS if all(a == b for a, b in zip(islice(days, ENOUGH), worked_out(word, first))))
    return rule if "COUNT" in rule else next(alike, rule)


def held(repeats: str, first: date, begin: date, end: date) -> Iterator[date]:
    """The days it is held on between two days, both counted."""
    for at in worked_out(repeats, first):
        if at.date() > end:
            return
        if at.date() >= begin:
            yield at.date()
