from typing import Annotated

from .. import Kit, rune


@rune("read")
async def search(kit: Kit, words: Annotated[str, "words to look for"]) -> str:
    """Search every scroll of your Chronicle."""
    return "\n".join(kit.home.chronicle.search(words)) or "Nothing in the Chronicle matches."
