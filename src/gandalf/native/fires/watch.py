from typing import Annotated

from ...agent.keeping import keep
from .. import Kit, rune


@rune("asks")  # the card says what is watched, how often, and what is done when it changes
async def watch(kit: Kit, name: Annotated[str, "a short plain name, such as visa_page"],
                what: Annotated[str, "what to watch: a public page's full address, or a file or folder in your workspace"],
                every: Annotated[str, "how often to look: an interval such as every 30m or every 6h, or a daily time such as 07:30"],
                spell: Annotated[str, "a saved spell to cast when it changes, told what changed; or empty"],
                remind: Annotated[str, "words to pass to the user when it changes, with what changed; or empty"]) -> str:
    """Watch a web page or a workspace file and wake when it changes: remind the user, or cast a saved spell. It
    looks on a schedule; the first look only notes how things are, and nothing is said while nothing changes.
    Give exactly one of spell and remind."""
    return await keep({"light_fire": name, "when": every, "spell": spell, "remind": remind, "watch": what,
                       "chat": kit.door.chat or ""}, kit.home, kit.door)
