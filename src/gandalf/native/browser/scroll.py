from typing import Annotated

from .. import Kit, rune
from . import page


@rune("read")
async def scroll(kit: Kit, direction: Annotated[str, "down or up"]) -> str:
    """Scroll the open page by a screenful."""
    at = await page(kit)
    await at.mouse.wheel(0, -700 if direction == "up" else 700)
    return f"Scrolled {'up' if direction == 'up' else 'down'}."
