"""Search the web. Prefers Google's Programmable Search when the house has those keys; otherwise Tavily."""

from typing import Annotated

import httpx

from .. import Kit, rune
from . import AGENT

TAVILY = "https://api.tavily.com/search"
GOOGLE = "https://www.googleapis.com/customsearch/v1"


@rune("read")
async def search(kit: Kit, words: Annotated[str, "what to search the web for"]) -> str:
    """Search the web. Returns titles, addresses and a line about each; fetch a page to read it.
    Uses Google Programmable Search when `web google_cse_key` and `web google_cse_cx` are set;
    otherwise Tavily (`web tavily_key`)."""
    house = kit.home.strongbox.house
    google_key, cx = house.get("web", "google_cse_key"), house.get("web", "google_cse_cx")
    if google_key and cx:
        return await google(words, google_key, cx)
    key = house.get("web", "tavily_key")
    if not key:
        raise ValueError(
            "no search key yet: add Google with `gandalf keyhole web google_cse_key` and "
            "`gandalf keyhole web google_cse_cx`, or Tavily with `gandalf keyhole web tavily_key`"
        )
    return await tavily(words, key)


async def google(words: str, key: str, cx: str) -> str:
    async with httpx.AsyncClient(timeout=20) as web:
        reply = await web.get(GOOGLE, params={"key": key, "cx": cx, "q": words, "num": 8}, headers=AGENT)
    reply.raise_for_status()
    found = reply.json().get("items") or []
    return "\n\n".join(
        f"{hit.get('title', '')}\n{hit.get('link', '')}\n{hit.get('snippet', '')}" for hit in found
    ) or "Nothing found."


async def tavily(words: str, key: str) -> str:
    async with httpx.AsyncClient(timeout=20) as web:
        reply = await web.post(TAVILY, json={"query": words, "max_results": 8},
                               headers={**AGENT, "Authorization": f"Bearer {key}"})
    reply.raise_for_status()
    found = reply.json().get("results", [])
    return "\n\n".join(f"{hit['title']}\n{hit['url']}\n{hit.get('content', '')}" for hit in found) or "Nothing found."
