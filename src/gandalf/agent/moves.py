"""The moves Gandalf can make, as the schema a mind must answer in. The SDK enforces it: no free-text JSON to parse."""

import json
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict


class Argument(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    value: str   # as text; the rune's schema says whether it is read back as a number or flag


class Cast(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cast: str    # "thread.rune_name"
    inputs: list[Argument]


class Grow(BaseModel):
    model_config = ConfigDict(extra="forbid")
    grow: str


class React(BaseModel):
    model_config = ConfigDict(extra="forbid")
    react: str   # one emoji


class Say(BaseModel):
    model_config = ConfigDict(extra="forbid")
    say: str


class Reply(BaseModel):
    """Exactly one move, plus what still remains. Empty next_steps and no cast ends the turn."""
    model_config = ConfigDict(extra="forbid")
    move: Cast | Grow | React | Say
    next_steps: str = ""


def as_dict(move: Cast | Grow | React | Say) -> dict[str, Any]:
    """The move as Gandalf's loop reads it: a cast's inputs become a name-to-value mapping."""
    if isinstance(move, Cast):
        return {"cast": move.cast, "inputs": {argument.name: argument.value for argument in move.inputs}}
    return move.model_dump()


def typed(schema: dict, inputs: dict[str, str]) -> dict[str, Any]:
    """Each input as the rune's schema types it: a number or flag is read back from its text as JSON."""
    kinds = {name: spec.get("type", "string") for name, spec in schema.get("properties", {}).items()}
    out: dict[str, Any] = {}
    for name, value in inputs.items():
        try:
            out[name] = value if kinds.get(name, "string") == "string" else json.loads(value)
        except json.JSONDecodeError:
            out[name] = value
    return out
