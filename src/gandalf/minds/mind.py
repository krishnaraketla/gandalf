from typing import Protocol, TypeVar

from pydantic import BaseModel

Shape = TypeVar("Shape", bound=BaseModel)


class Mind(Protocol):
    """Anything that can answer a prompt in a given shape: a hosted model, a local model, or a script in tests.

    The answer is always an instance of the shape, enforced by the provider's structured output, never parsed from text.
    """

    async def ask(self, system: str, prompt: str, shape: type[Shape]) -> Shape: ...
