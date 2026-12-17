from typing import Annotated

import httpx

from .. import Kit, rune
from . import AGENT

ENDPOINT = "https://api.tavily.com/search"  # a free monthly tier; the key belongs to the house, not to one person


@rune("read")
async def search(kit: Kit, words: Annotated[str, "what to search the web for"]) -> str:
    """Search the web. Returns titles, addresses and a line about each; fetch a page to read it."""
    key = kit.home.strongbox.house.get("web", "tavily_key")
    if not key:
        raise ValueError("no search key yet: the user can add one with `gandalf keyhole web tavily_key`")
    async with httpx.AsyncClient(timeout=20) as web:
        reply = await web.post(ENDPOINT, json={"query": words, "max_results": 8}, headers={**AGENT, "Authorization": f"Bearer {key}"})
    reply.raise_for_status()
    found = reply.json().get("results", [])
    return "\n\n".join(f"{hit['title']}\n{hit['url']}\n{hit.get('content', '')}" for hit in found) or "Nothing found."
