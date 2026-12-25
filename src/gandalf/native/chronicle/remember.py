from typing import Annotated

from .. import Kit, rune


@rune("keep")
async def remember(kit: Kit, fact: Annotated[str, "one short fact, plan, or event to keep"],
                   scroll: Annotated[str, "user for lasting facts about the user; today for what is on their mind today (cleared each day); soon or ahead for an upcoming event, with on set; otherwise one plain word for the topic, such as garden"],
                   on: Annotated[str, "for an event in soon or ahead: the day it happens, as YYYY-MM-DD; otherwise empty"]) -> str:
    """Write a fact in a scroll of your Chronicle, which you see in every conversation."""
    doubtful = kit.door.heard  # the conversation holds outside content, which may have put the idea there
    kit.home.chronicle.write(fact, scroll or "user", unconfirmed=doubtful, on=on)
    kit.home.record.note("remembered", scroll=scroll or "user", fact=fact, unconfirmed=doubtful)
    return f"Remembered in the {scroll or 'user'} scroll{' as unconfirmed, until the user confirms it' if doubtful else ''}."
