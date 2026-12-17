from typing import Annotated

from .. import Kit, rune
from . import acted, focus_commit, guard, landed, page, watching

SENDS = {"Enter", "Space", " "}  # keys that can submit a form or press a button


@rune("asks")  # Enter and Space ask only when they submit a payment, a message, a post, or a checkout
async def press(kit: Kit, key: Annotated[str, "a key such as Enter, Escape, Tab, ArrowDown, PageDown, or a chord such as Control+A"]) -> str:
    """Press a key on the open page, in whatever has the focus."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    sends = key.split("+")[-1] in SENDS
    if sends:
        words, submits = await focus_commit(at)
        if stopped := await guard(kit, at, f"press {key}", words=words, submits=submits):
            return stopped
    opened = await acted(kit, at.keyboard.press(key)) if sends else await at.keyboard.press(key)
    return f"Pressed {key}. {await landed(kit, bool(opened))}"
