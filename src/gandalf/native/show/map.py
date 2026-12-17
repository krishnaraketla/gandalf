import re
from typing import Annotated

import httpx

from .. import Kit, rune
from ..web import AGENT
from . import shown

FINDER = "https://nominatim.openstreetmap.org/search"  # OpenStreetMap's own place finder


async def where(place: str) -> tuple[float, float, str]:
    """The place's latitude, longitude and full name. Only the place's words are sent."""
    if found := re.fullmatch(r"\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*", place):
        return float(found[1]), float(found[2]), place.strip()
    async with httpx.AsyncClient(headers=AGENT, timeout=15) as web:
        reply = await web.get(FINDER, params={"q": place, "format": "jsonv2", "limit": 1})
    reply.raise_for_status()
    if not (hits := reply.json()):
        raise ValueError(f"no place called {place!r} was found on the map")
    return float(hits[0]["lat"]), float(hits[0]["lon"]), hits[0].get("display_name", place)


@rune("read")
async def map(kit: Kit, place: Annotated[str, "an address, a place's name with its town, or a latitude and longitude such as 48.8584, 2.2945"],
              label: Annotated[str, "what to call it on the map, such as Dinner at Septime; or empty"]) -> str:
    """Show a map of a place in the chat, with a pin, and links to open it in a maps app."""
    lat, lon, name = await where(place)
    await shown(kit, "map", title=label or name, place=name, lat=lat, lon=lon)
    return f"Shown in the chat: a map of {name} ({lat:.5f}, {lon:.5f})."
