"""The shape a mind must answer in when it forges runes. Lists of name/value pairs, never free mappings,
because a provider's structured output cannot hold an open-ended object. Converted into a Rune, which checks it."""

from typing import Literal

from pydantic import BaseModel, ConfigDict

from .rune import Check, Pick, Output, Rune, Step


class Pair(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    value: str


class Target(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    selectors: list[str]   # most trusted first


class Field(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    target: str
    attr: str = ""         # empty means the element's text


class OutputDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fields: list[Field]
    rows: str = ""         # a target that repeats; empty means one record for the whole page


class RuneDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    description: str
    kind: Literal["read", "write"]
    inputs: list[Pair]            # what each input means, by name
    secrets: list[Pair]           # what each secret is, by name; never an input
    targets: list[Target]
    steps: list[Step]
    checks: list[Check]
    output: OutputDraft | None
    trials: list[list[Pair]]      # sample inputs the Proving Grounds casts with


class Forged(BaseModel):
    model_config = ConfigDict(extra="forbid")
    runes: list[RuneDraft]


def to_rune(draft: RuneDraft, app: str) -> Rune:
    """A draft as a candidate Rune. Rune's own checks reject what does not hang together."""
    output = None
    if draft.output:
        output = Output(fields={field.name: Pick(target=field.target, attr=field.attr) for field in draft.output.fields},
                        rows=draft.output.rows)
    return Rune(
        name=draft.name, app=app, description=draft.description, kind=draft.kind, status="candidate",
        inputs={pair.name: pair.value for pair in draft.inputs},
        secrets={pair.name: pair.value for pair in draft.secrets},
        targets={target.name: target.selectors for target in draft.targets},
        steps=draft.steps, checks=draft.checks, output=output,
        trials=[{pair.name: pair.value for pair in trial} for trial in draft.trials],
    )


def to_runes(forged: Forged, app: str) -> list[Rune]:
    return [to_rune(draft, app) for draft in forged.runes]
