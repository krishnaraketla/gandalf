from typing import Annotated

from .. import Kit, rune
from . import NAME, news, page, web


@rune("read")
async def new_tab(kit: Kit, url: Annotated[str, "the page's full address"]) -> str:
    """Open a page in a new tab, keeping the one you are on. You move to the new tab; browser.tabs lists them all."""
    at, url = await page(kit), web(url)
    tab = kit.sessions[NAME].page = await at.context.new_page()
    await tab.goto(url)
    return f"Opened {tab.url} in a new tab: {await tab.title()}{news(kit)}"
