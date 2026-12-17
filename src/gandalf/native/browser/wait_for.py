import asyncio
import math
import time
from typing import Annotated

from playwright.async_api import Error

from .. import Kit, rune
from . import locate, news, page

LONGEST = 30  # seconds


@rune("read")
async def wait_for(kit: Kit, what: Annotated[str, "some text, a button's words, or a CSS selector to wait for; empty to just wait"],
                   seconds: Annotated[str, "the most seconds to wait, up to 30, such as 10"],
                   gone: Annotated[str, "yes to wait until it is gone (a spinner, 'Loading...'), otherwise empty"]) -> str:
    """Wait until something appears on the open page, or is gone, such as a result that loads after a search."""
    try:
        longest = float(seconds or 10)
    except ValueError:
        longest = math.nan
    if math.isnan(longest):
        raise ValueError(f"{seconds!r} is not a number of seconds")
    longest = min(max(longest, 0), LONGEST)
    await page(kit)  # waits for no one while the user holds the browser
    if not what.strip():
        await asyncio.sleep(longest)
        return f"Waited {longest:g} seconds.{news(kit)}"
    leaving, began = gone.strip().lower() in ("yes", "true", "gone"), time.monotonic()
    while True:
        try:
            found, _ = await locate(await page(kit), what)
            there = await found.is_visible()
        except (ValueError, Error):  # not there yet, or the page is between loads
            there = False
        if there != leaving:
            waited = time.monotonic() - began
            return f"{what!r} {'is gone' if leaving else 'is there'} after {waited:.1f} seconds.{news(kit)}"
        if time.monotonic() - began >= longest:
            return f"Not done: {what!r} {'was still there' if leaving else 'did not appear'} after {longest:g} seconds.{news(kit)}"
        await asyncio.sleep(0.4)
