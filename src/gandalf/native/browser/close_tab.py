from .. import Kit, rune
from . import NAME, landed, page, tabs_of


@rune("read")
async def close_tab(kit: Kit) -> str:
    """Close the tab you are on and go back to the one opened before it. The last tab stays open."""
    at = await page(kit)
    left = [tab for tab in tabs_of(at.context) if tab is not at]
    if not left:
        raise ValueError("this is the only tab; open another page in it instead")
    await at.close()
    kit.sessions[NAME].page = left[-1]
    await left[-1].bring_to_front()
    return f"Closed the tab. {await landed(kit)}"
