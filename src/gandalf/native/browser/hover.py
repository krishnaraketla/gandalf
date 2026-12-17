from typing import Annotated

from .. import Kit, rune
from . import locate, news, page


@rune("read")
async def hover(kit: Kit, target: Annotated[str, "a menu, button or link's words, some text on the page, or a CSS selector"]) -> str:
    """Rest the pointer on something, to open a menu or show a tip that only appears on hover. Then read the page."""
    at = await page(kit)
    found, _ = await locate(at, target)
    await found.hover()
    return f"The pointer is on {target!r}.{news(kit)}"
