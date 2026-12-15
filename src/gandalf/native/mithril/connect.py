from typing import Annotated

from ...mithril import admit, registry
from .. import Kit, rune


@rune("asks")  # admit shows the user what will be opened, then each tool: more than the inputs say
async def connect(kit: Kit,
                  name: Annotated[str, "a short plain name to call the app, such as gmail"],
                  found: Annotated[str, "the name right after the word starter or registry in seek's result, or an https address the user gave"]) -> str:
    """Connect an app that seek found, or one whose address the user gave. The user is shown what
    will be opened, then each of its tools, and decides."""
    name = name.strip().lower()  # names are plain and lowercase; a capital letter is not a reason to fail
    outcome = await admit.connect(kit.home, kit.door, await registry.resolve(name, found, {}))
    if outcome.startswith("Done"):
        await kit.join(next(card for card in kit.home.threads.all() if card.name == name))
    return outcome
