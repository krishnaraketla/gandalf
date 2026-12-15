from typing import Annotated

from .. import Kit, rune


@rune("write")
async def forget(kit: Kit, scroll: Annotated[str, "the scroll's name"],
                 words: Annotated[str, "words in the fact to forget; every line holding them goes"]) -> str:
    """Forget a fact: remove it from a scroll of your Chronicle."""
    gone = kit.home.chronicle.forget(scroll, words)
    return f"Forgot {gone} line{'s' * (gone != 1)} from the {scroll} scroll."
