from typing import Annotated

from .. import Kit, rune
from . import allowed, find, page


@rune("asks")  # the card shows the page's address as well as what is clicked
async def click(kit: Kit, target: Annotated[str, "a button or link's words, some text on the page, or a CSS selector"]) -> str:
    """Click something on the open page."""
    at = await page(kit)
    found = await find(at, target)
    if not await allowed(kit, at, f"click {target!r}"):
        return "Not done: the user did not approve it."
    await found.click()
    await at.wait_for_load_state()
    return f"Clicked {target!r}. Now on {at.url}: {await at.title()}"
