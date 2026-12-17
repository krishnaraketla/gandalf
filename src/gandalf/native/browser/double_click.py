from typing import Annotated

from .. import Kit, rune
from . import acted, guard, landed, locate, page


@rune("asks")  # a card only when this pays, sends, posts, or deletes an account
async def double_click(kit: Kit, target: Annotated[str, "a button or link's words, some text on the page, or a CSS selector"]) -> str:
    """Double-click something on the open page, such as a word to select it or an item to open it."""
    at = await page(kit)
    found, frame = await locate(at, target)
    if stopped := await guard(kit, at, f"double-click {target!r}", frame, found, target):
        return stopped
    opened = await acted(kit, found.dblclick())
    return f"Double-clicked {target!r}. {await landed(kit, opened)}"
