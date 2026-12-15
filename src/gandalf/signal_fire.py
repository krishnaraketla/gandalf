"""Signal Fires: light each one when it is due. The last lighting is read from the Seeing-stone Record.
A scheduler runs `gandalf light` every minute, on any machine, and each run lights what is due and stops."""

import fcntl
import re
from datetime import datetime, timedelta
from pathlib import Path

from .seeing_stone import Record
from .spellbook import Fire, Spellbook


def due(fire: Fire, last: datetime | None, now: datetime) -> bool:
    if fire.once:  # a lighting before its time was an older fire of the same name
        return now >= fire.at and (last is None or last < fire.at)
    if gap := every(fire):
        return last is None or now - last >= gap
    today = daily(fire, now)
    return now >= today and (last is None or last < today)


def next_burn(fire: Fire, last: datetime | None, now: datetime) -> datetime:
    """When the fire burns next: now, if it is due."""
    if due(fire, last, now):
        return now
    if fire.once:
        return fire.at
    if gap := every(fire):
        return last + gap
    today = daily(fire, now)
    return today if now < today else today + timedelta(days=1)


def every(fire: Fire) -> timedelta | None:
    if found := re.fullmatch(r"every (\d+)([mh])", fire.when):
        return timedelta(minutes=int(found[1]) * (60 if found[2] == "h" else 1))


def daily(fire: Fire, now: datetime) -> datetime:
    hour, minute = map(int, fire.when.split(":"))
    return now.replace(hour=hour, minute=minute, second=0, microsecond=0)


def lit(record: Record, name: str) -> datetime | None:
    """When the fire was last lit, from the Record."""
    times = [entry["at"] for entry in record.entries("signal_fire") if entry["name"] == name]
    return datetime.fromisoformat(times[-1]) if times else None


async def light_due(spellbook: Spellbook, record: Record, light, now: datetime | None = None) -> None:
    now = now or datetime.now().astimezone()
    for fire in spellbook.fires():
        if due(fire, lit(record, fire.name), now):
            record.note("signal_fire", name=fire.name)  # noted first, so a failing fire is not relit every tick
            try:
                outcome = await light(fire)
            except Exception as problem:  # one bad fire must not put out the others
                outcome = f"failed: {type(problem).__name__}: {problem}"
            record.note("fire_out", name=fire.name, outcome=outcome)
            if fire.once:
                spellbook.forget(Fire, fire.name)  # burnt out


async def light_home(root: Path, spellbook: Spellbook, record: Record, light, now: datetime | None = None) -> bool:
    """Lights one home's due fires, unless another run is lighting them at this moment (then nothing is done
    and False is returned). A lock file in the home keeps two scheduled runs from lighting the same fire twice."""
    root.mkdir(parents=True, exist_ok=True)
    with (root / "fires.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return False
        await light_due(spellbook, record, light, now)
        return True
