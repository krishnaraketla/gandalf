from .. import Kit, rune
from . import news, page


@rune("read")
async def forward(kit: Kit) -> str:
    """Go forward again after going back, as the browser's forward button does."""
    at = await page(kit)
    if not await at.go_forward():
        return f"There is no page to go forward to. Still on {at.url}: {await at.title()}"
    return f"Forward on {at.url}: {await at.title()}{news(kit)}"
