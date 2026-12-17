from .. import Kit, rune
from . import news, page


@rune("read")
async def back(kit: Kit) -> str:
    """Go back to the page before, as the browser's back button does."""
    at = await page(kit)
    await at.go_back()
    return f"Back on {at.url}: {await at.title()}{news(kit)}"
