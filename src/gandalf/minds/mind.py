from dataclasses import dataclass
from typing import Literal, Protocol, TypeVar

from pydantic import BaseModel

Shape = TypeVar("Shape", bound=BaseModel)
Source = Literal["user", "gandalf", "harness", "outside"]


@dataclass(frozen=True)
class Message:
    """One thing said in a conversation, with who said it kept as data: the user, Gandalf, the harness,
    or someone outside (a web page, a file, an app's reply). Only the user's words are instructions."""

    source: Source
    text: str
    cast: dict | None = None  # on a rune's result: the cast it answers, so a mind shows the pair as a tool call and its result


class Mind(Protocol):
    """Anything that can answer a prompt in a given shape: a hosted model, a local model, or a script in tests.

    The prompt is a conversation, or a bare string for one message from the user. The answer is always an
    instance of the shape, enforced by the provider's structured output, never parsed from text.
    """

    async def ask(self, system: str, prompt: str | list[Message], shape: type[Shape]) -> Shape: ...
