from typing import Annotated

from .. import Kit, rune


@rune("write")
async def done(kit: Kit, scroll: Annotated[str, "today, soon or ahead: the scroll the event is in"],
               words: Annotated[str, "words in the event that is done"]) -> str:
    """Mark an upcoming event or task as done: it leaves the Horizon page, and stays in its scroll."""
    marked = kit.home.chronicle.done(scroll, words)
    return f"Marked {marked} line{'s' * (marked != 1)} done in the {scroll} scroll."
