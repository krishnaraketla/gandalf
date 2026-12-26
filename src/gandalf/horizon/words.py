"""An event, and how it repeats, in words."""

from datetime import date

from .event import parsed
from .repeats import WORDS

NOTED = 200  # how much of an event's notes a line shows
DAYS = {"MO": "Mon", "TU": "Tue", "WE": "Wed", "TH": "Thu", "FR": "Fri", "SA": "Sat", "SU": "Sun"}
UNITS = {"DAILY": "day", "WEEKLY": "week", "MONTHLY": "month", "YEARLY": "year"}
NTH = {"1": "first", "2": "second", "3": "third", "4": "fourth", "5": "fifth", "-1": "last"}


def line(item: dict) -> str:
    """An event in one line, for Gandalf to read and the user to approve."""
    start, end = item["start"], item["end"].removeprefix(f"{item['start'][:10]} ")
    notes = " ".join(item["notes"].split())[:NOTED]
    said = [
        f"{parsed(start):%a} {start}" + (f" to {end}" if end else "") + ("" if len(start) > 10 else ", all day"),
        item["title"],
        item["where"] and f"at {item['where']}",
        spoken(item["repeats"]) + (f" until {item['until']}" if item["until"] else ""),
        item["zone"] and f"on the clock of {item['zone']}, where it is {item['on']}{item['first'][10:]}",
        "done" if item["done"] else "",
        "unconfirmed" if item["unconfirmed"] else "",
        notes and ("has notes" if item["uid"] else f"notes: {notes}"),  # those brought in may be anyone's words: read only when asked for
    ]
    return f"{item['id']}: {'; '.join(filter(None, said))}"


def spoken(repeats: str) -> str:
    """A repeat rule as a person would say it: every 2 weeks on Mon, Wed."""
    if not repeats or repeats in WORDS:
        return repeats
    rule = dict(part.split("=") for part in repeats.split(";"))
    every, place, unit = rule.get("INTERVAL", "1"), rule.get("BYSETPOS"), UNITS[rule["FREQ"]]
    said = [f"every {unit}" if every == "1" else f"every {every} {unit}s"]
    for name, say in {"BYDAY": weekday, "BYMONTHDAY": lambda day: "the last day" if day == "-1" else f"day {day}"}.items():
        if name in rule:
            said.append("on " + (f"the {NTH.get(place, place)} " if place else "") + ", ".join(map(say, rule[name].split(","))))
    if "BYMONTH" in rule:
        said.append("in " + ", ".join(f"{date(2000, int(month), 1):%b}" for month in rule["BYMONTH"].split(",")))
    return " ".join(said) + (f", {rule['COUNT']} times" if "COUNT" in rule else "")


def weekday(day: str) -> str:
    """2TU is the second Tue."""
    nth, name = day[:-2].lstrip("+"), DAYS[day[-2:]]
    return f"the {NTH.get(nth, nth)} {name}" if nth else name
