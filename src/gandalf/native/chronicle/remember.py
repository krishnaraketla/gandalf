from typing import Annotated

from .. import Kit, rune


@rune("keep")
async def remember(kit: Kit, fact: Annotated[str, "one short, lasting fact"],
                   scroll: Annotated[str, "user for facts about the user; otherwise one plain word for the topic, such as garden"]) -> str:
    """Write a fact in a scroll of your Chronicle, which you see in every conversation."""
    doubtful = kit.door.heard  # this turn read outside content, which may have put the idea there
    kit.home.chronicle.write(fact, scroll or "user", unconfirmed=doubtful)
    kit.home.record.note("remembered", scroll=scroll or "user", fact=fact, unconfirmed=doubtful)
    return f"Remembered in the {scroll or 'user'} scroll{' as unconfirmed, until the user confirms it' if doubtful else ''}."
