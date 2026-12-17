from typing import Annotated

from .. import Kit, rune
from . import SHOWN, page_text


@rune("read")
async def fetch(kit: Kit, url: Annotated[str, "the page's full address, starting with https://"]) -> str:
    """Read a public web page as text. Nothing of the user's is sent with the request."""
    url, text = await page_text(url)
    return f"{url}\n\n{text[:SHOWN]}"
