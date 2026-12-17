from typing import Annotated

from .. import Kit, rune
from . import NAME, landed, page, tabs_of


@rune("read")
async def switch_tab(kit: Kit, number: Annotated[str, "the tab's number, as browser.tabs lists them"]) -> str:
    """Go to another open tab. The live view follows."""
    open_tabs = tabs_of((await page(kit)).context)
    if not number.strip().isdigit() or not 1 <= int(number) <= len(open_tabs):
        raise ValueError(f"there is no tab {number}; there are {len(open_tabs)}")
    tab = kit.sessions[NAME].page = open_tabs[int(number) - 1]
    await tab.bring_to_front()
    return f"On tab {int(number)}. {await landed(kit)}"
