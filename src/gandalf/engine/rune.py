"""A rune: one atomic action in an app, stored as data so it can be replayed, proven and repaired."""

import re
from typing import Literal

from pydantic import BaseModel, model_validator


class Step(BaseModel):
    do: Literal["goto", "fill", "click", "press", "select", "reload"]
    target: str = ""
    value: str = ""


class Check(BaseModel):
    """What must be true after the steps. A rune is proven by its result, never by its clicks."""

    that: Literal["url_contains", "visible", "text_contains", "min_count"]
    target: str = ""
    value: str = ""


class Pick(BaseModel):
    target: str
    attr: str = ""  # empty means the element's text


class Output(BaseModel):
    fields: dict[str, Pick]
    rows: str = ""  # a target that repeats; empty means one record for the whole page


class Rune(BaseModel):
    name: str
    app: str
    description: str
    kind: Literal["read", "write"]
    status: Literal["candidate", "proven", "broken"] = "candidate"
    inputs: dict[str, str] = {}      # name -> what it means
    secrets: dict[str, str] = {}     # name -> what it is; the harness supplies these from the Strong Box
    targets: dict[str, list[str]]    # name -> Playwright selectors, most trusted first
    steps: list[Step]
    checks: list[Check] = []
    output: Output | None = None
    trials: list[dict[str, str]] = []  # sample inputs the Proving Grounds casts with

    @model_validator(mode="after")
    def hangs_together(self):
        if not self.name.isidentifier():
            raise ValueError(f"rune name must be a plain identifier: {self.name!r}")
        parts = [*self.steps, *self.checks]
        picks = list(self.output.fields.values()) if self.output else []
        used = {part.target for part in parts + picks} | {self.output.rows if self.output else ""}
        if unknown := used - {""} - set(self.targets):
            raise ValueError(f"targets used but not defined: {sorted(unknown)}")
        asked = {name for part in parts for name in re.findall(r"\{(\w+)\}", part.value)}
        if unknown := asked - set(self.inputs) - set(self.secrets):
            raise ValueError(f"inputs used but not defined: {sorted(unknown)}")
        elsewhere = "".join(part.value for part in parts if getattr(part, "do", "") != "fill")
        if leaked := [name for name in self.secrets if f"{{{name}}}" in elsewhere or name in self.inputs]:
            raise ValueError(f"a secret may only be the value of a fill step: {leaked}")
        return self
