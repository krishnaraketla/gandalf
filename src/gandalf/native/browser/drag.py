from typing import Annotated

from .. import Kit, rune
from . import landed, locate, page, watching


@rune("asks")  # the card names both ends, and the page
async def drag(kit: Kit, source: Annotated[str, "what to pick up: its words, some text on it, or a CSS selector"],
               target: Annotated[str, "where to drop it: its words, some text on it, or a CSS selector"]) -> str:
    """Drag something on the open page and drop it on something else, such as a card onto a column."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    (held, frame), (onto, other) = await locate(at, source), await locate(at, target)
    if frame != other:
        raise ValueError("the two are in different frames, and nothing can be dragged between frames")
    await held.drag_to(onto)
    return f"Dragged {source!r} onto {target!r}. {await landed(kit)}"
