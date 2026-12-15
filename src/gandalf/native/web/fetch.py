from typing import Annotated
from urllib.parse import urljoin

import httpx

from .. import Kit, rune
from . import AGENT, SHOWN, public, readable


@rune("read")
async def fetch(kit: Kit, url: Annotated[str, "the page's full address, starting with https://"]) -> str:
    """Read a public web page as text. Nothing of the user's is sent with the request."""
    async with httpx.AsyncClient(headers=AGENT, timeout=20, follow_redirects=False) as web:
        for _ in range(5):  # each hop is checked, so a redirect cannot lead somewhere private
            reply = await web.get(public(url))
            if not reply.is_redirect:
                break
            url = urljoin(url, reply.headers["location"])
    reply.raise_for_status()
    text = readable(reply.text) if "html" in reply.headers.get("content-type", "") else reply.text
    return f"{url}\n\n{text[:SHOWN]}"
