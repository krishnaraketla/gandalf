from typing import Annotated

from .. import Kit, rune


@rune("keep")
async def remember(kit: Kit, fact: Annotated[str, "one short fact or plan to keep"],
                   scroll: Annotated[str, "user for lasting facts about the user; today for what is on their mind today (cleared each day); otherwise one plain word for the topic, such as garden"]) -> str:
    """Write a fact in a scroll of your Chronicle, which you see in every conversation. An event or a task with a day goes on the Horizon instead."""
    doubtful = kit.door.heard  # the conversation holds outside content, which may have put the idea there
    kit.home.chronicle.write(fact, scroll or "user", unconfirmed=doubtful)
    kit.home.record.note("remembered", scroll=scroll or "user", fact=fact, unconfirmed=doubtful)
    return f"Remembered in the {scroll or 'user'} scroll{' as unconfirmed, until the user confirms it' if doubtful else ''}."
