from typing import Annotated

from .. import Kit, rune


@rune("write")
async def confirm(kit: Kit, scroll: Annotated[str, "the scroll's name"],
                  words: Annotated[str, "words in the unconfirmed fact"]) -> str:
    """Ask the user to confirm an unconfirmed fact; on their yes it stops being marked."""
    done = kit.home.chronicle.confirm(scroll, words)
    return f"Confirmed {done} line{'s' * (done != 1)} in the {scroll} scroll."
