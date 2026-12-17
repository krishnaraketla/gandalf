from typing import Annotated

from .. import Kit, rune
from . import checkable, kind, landed, locate, page, watching, yes


@rune("asks")  # the card shows the box, which way, and the page
async def tick(kit: Kit, target: Annotated[str, "the checkbox, radio button or switch: its label, or a CSS selector"],
               ticked: Annotated[str, "yes to tick it (or choose the radio button), no to untick it"]) -> str:
    """Tick or untick a checkbox or switch, or choose a radio button, on the open page."""
    on, at = yes(ticked), await page(kit)
    if stopped := watching(kit):
        return stopped
    found, _ = await locate(at, target, field=True)
    try:
        checkable(await kind(found), on)
    except ValueError as problem:
        raise ValueError(f"{target!r}: {problem}") from None
    await found.set_checked(on)
    return f"{'Ticked' if on else 'Unticked'} {target!r}. {await landed(kit)}"
