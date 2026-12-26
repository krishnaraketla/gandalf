"""The spellbook: spells Gandalf can repeat, and the Signal Fires that light them when nobody is watching."""

import re
from datetime import datetime
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, StringConstraints, model_validator

from .names import PLAIN, Name

TIME = r"([01]\d|2[0-3]):[0-5]\d"
ONCE = rf"\d{{4}}-\d\d-\d\d {TIME}"  # "2026-12-15 17:00": lit once, then put out
WHEN = rf"{TIME}|every [1-9]\d*[mh]|{ONCE}"  # "07:30" each day, "every 6h", "every 30m", or once


class Spell(BaseModel):
    name: Name
    words: Annotated[str, StringConstraints(min_length=1)]  # what Gandalf is asked to do, as the user would say it


class Fire(BaseModel):
    """A Signal Fire: when to cast a spell, re-prove an app's runes, or remind the user, unattended."""

    name: Name
    when: str
    spell: str = ""
    health: str = ""  # an app whose trusted read runes are re-proven
    remind: str = ""  # a reminder: these words are passed to the user, and nothing is cast
    chat: str = ""    # the chat it was lit from, where what it tells the user is kept
    watch: str = ""   # a public page's address or a workspace path: the fire looks at it each time, and acts only when it changed

    @model_validator(mode="after")
    def makes_sense(self):
        if not re.fullmatch(WHEN, self.when):
            raise ValueError(f"when must look like 07:30, every 6h or 2026-12-15 17:00, not {self.when!r}")
        if self.once:
            self.at  # a date that does not exist, such as 2026-02-30, is a ValueError
        if [bool(self.spell), bool(self.health), bool(self.remind)].count(True) != 1:
            raise ValueError("a fire lights one thing: a spell, a health check or a reminder")
        if self.watch and (self.once or self.health):
            raise ValueError("a watch looks again and again, so give it an interval or a daily time, and a spell or a reminder")
        return self

    @property
    def once(self) -> bool:
        return bool(re.fullmatch(ONCE, self.when))

    @property
    def at(self) -> datetime:
        """When a one-time fire is lit, in local time."""
        return datetime.strptime(self.when, "%Y-%m-%d %H:%M").astimezone()

    def does(self) -> str:
        doing = f"casts /{self.spell}" if self.spell else f"re-proves {self.health}'s read runes" if self.health else f"reminds you: {self.remind}"
        return f"watches {self.watch} and, when it changes, {doing}" if self.watch else doing


class Spellbook:
    def __init__(self, root: Path):
        self.root = Path(root)

    def save(self, page: Spell | Fire) -> None:
        path = self._shelf(type(page)) / f"{page.name}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump(page.model_dump(), sort_keys=False, allow_unicode=True))

    def forget(self, kind: type, name: str) -> None:
        if re.fullmatch(PLAIN, name):
            (self._shelf(kind) / f"{name}.yaml").unlink(missing_ok=True)

    def spells(self) -> dict[str, Spell]:
        return {spell.name: spell for spell in self._read(Spell)}

    def fires(self) -> list[Fire]:
        return self._read(Fire)

    def words_for(self, said: str) -> tuple[str, str]:
        """What to do, and the spell's name if /name was said. An unknown /name is a KeyError."""
        if not said.startswith("/"):
            return said, ""
        name, _, files = said[1:].partition("\n")  # files attached to it are named under it
        return f"{self.spells()[name.strip()].words}\n{files}".strip(), name.strip()

    def _shelf(self, kind: type) -> Path:
        return self.root / f"{kind.__name__.lower()}s"

    def _read(self, kind: type) -> list:
        return [kind(**yaml.safe_load(file.read_text())) for file in sorted(self._shelf(kind).glob("*.yaml"))]
