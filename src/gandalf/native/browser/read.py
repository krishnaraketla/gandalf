from .. import Kit, rune
from . import SHOWN, page, shot


@rune("read")
async def read(kit: Kit) -> str:
    """Read the open page as text. A screenshot of it goes to the live view and the Record."""
    at = await page(kit)
    text = await at.inner_text("body")
    return f"{at.url} ({await at.title()}), screenshot {await shot(kit, at)}\n\n{text[:SHOWN]}"
