from typing import Annotated

from .. import Kit, rune
from . import choices, shown


@rune("read")
async def options(kit: Kit, prompt: Annotated[str, "a few words above the buttons, such as Want me to go on?"],
                  options: Annotated[str, "the replies the user can tap, separated by |, such as Book it|Show me more|Not now"]) -> str:
    """Put reply buttons under your answer. Tapping one sends its words as the user's next message. It does not wait:
    you still answer with say. For when the user must choose before you can go on, cast user.ask instead."""
    picked = choices(options)
    if not picked:
        raise ValueError("give at least one option")
    return await shown(kit, "options", title=prompt, options=picked)
