from typing import Annotated

from .. import Kit, rune
from . import news, page, web


@rune("read")
async def open(kit: Kit, url: Annotated[str, "the page's full address"]) -> str:
    """Open a page in your browser. Then read it, or click and type on it."""
    at = await page(kit)
    await at.goto(web(url))
    return f"Opened {at.url}: {await at.title()}{news(kit)}"
