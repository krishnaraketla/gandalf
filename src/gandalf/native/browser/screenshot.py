from .. import Kit, rune
from . import page, shot


@rune("read")
async def screenshot(kit: Kit) -> str:
    """Take a screenshot of the open page, for the live view and the Record."""
    return f"Saved {await shot(kit, await page(kit))}."
