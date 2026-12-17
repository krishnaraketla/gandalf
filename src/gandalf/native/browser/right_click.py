from typing import Annotated

from .. import Kit, rune
from . import landed, locate, page, watching


@rune("asks")  # the card shows the page's address as well as what is clicked
async def right_click(kit: Kit, target: Annotated[str, "a button or link's words, some text on the page, or a CSS selector"]) -> str:
    """Right-click something on the open page, to open the page's own menu for it. Then read the page to see the menu."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    found, _ = await locate(at, target)
    await found.click(button="right")
    return f"Right-clicked {target!r}. {await landed(kit)}"
