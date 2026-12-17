from typing import Annotated

from .. import Kit, rune
from . import acted, guard, landed, locate, page


@rune("asks")  # a card only when this pays, sends, posts, or deletes an account, and the card names the page
async def click(kit: Kit, target: Annotated[str, "a button or link's words, some text on the page, or a CSS selector"]) -> str:
    """Click something on the open page. Ordinary clicks run. Paying, sending a message, posting, deleting an account,
    and submitting a checkout or payment page ask first."""
    at = await page(kit)
    found, frame = await locate(at, target)
    if stopped := await guard(kit, at, f"click {target!r}", frame, found, target):
        return stopped
    opened = await acted(kit, found.click())
    return f"Clicked {target!r}. {await landed(kit, opened)}"
