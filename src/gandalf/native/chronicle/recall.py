from typing import Annotated

from .. import Kit, rune


@rune("read")
async def recall(kit: Kit, scroll: Annotated[str, "the scroll's name; empty for a list of them"]) -> str:
    """Read one scroll of your Chronicle in full, or list the scrolls there are."""
    scrolls = kit.home.chronicle.scrolls()
    if not scroll:
        return ", ".join(scrolls) or "The Chronicle is empty."
    if scroll not in scrolls:
        raise ValueError(f"there is no scroll named {scroll}")
    return scrolls[scroll] or f"The {scroll} scroll is empty."
