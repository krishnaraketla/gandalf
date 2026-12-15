from typing import Annotated

from ...mithril import admit
from .. import Kit, rune


@rune("asks")  # the question shows where the thread leads, not just its name
async def cut(kit: Kit, name: Annotated[str, "the app's name"]) -> str:
    """Remove a connected outside app."""
    card = next((card for card in kit.home.threads.all() if card.name == name), None)
    if not card or not await kit.door.approve(f"Cut the mithril thread to {name}?\n  {card.where}"):
        return f"Not done: {'the user did not approve it' if card else f'there is no outside thread named {name}'}."
    admit.cut(kit.home, card)
    kit.drop(name)
    return f"Done. {name} is cut."
