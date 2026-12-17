from typing import Annotated

from .. import Kit, rune
from . import NAME, page


@rune("read")
async def hand_over(kit: Kit, why: Annotated[str, "what you need the user to do, such as sign in to their bank, or solve the puzzle"]) -> str:
    """Hand the browser to the user and wait: they see it live, click and type in it themselves, then hand it back.
    For a sign-in you cannot do with a saved secret, a two-step code, a puzzle, or anything only they should do."""
    at = await page(kit)
    session = kit.sessions[NAME]
    session.held = True
    kit.home.record.note("browser_handed", url=at.url)
    try:
        back = await kit.door.hand_over(why, at.url)
    finally:
        session.held = False
    if not back:
        return "Not done: the user could not take the browser (they are away, or there is no live view here)."
    at = await page(kit)
    return f"The user handed the browser back. It is on {at.url}: {await at.title()}"
