from typing import Annotated

from .. import Kit, rune
from . import locate, page


@rune("read")
async def scroll_to(kit: Kit, target: Annotated[str, "some text on the page, a button or link's words, or a CSS selector"]) -> str:
    """Scroll the open page until something is in view, such as a section further down."""
    at = await page(kit)
    found, _ = await locate(at, target)
    await found.scroll_into_view_if_needed()
    return f"Scrolled to {target!r}."
