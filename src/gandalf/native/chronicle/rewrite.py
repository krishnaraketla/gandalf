from typing import Annotated

from .. import Kit, rune


@rune("write")
async def rewrite(kit: Kit, scroll: Annotated[str, "the scroll to replace: user, today, soon, ahead, or one plain word"],
                  notes: Annotated[str, "the whole scroll, one note per line, as recall shows them: YYYY-MM-DD: text (soon and ahead need the day)"]) -> str:
    """Replace every note of a Chronicle scroll with a consolidated set. The user reads every line on the approval card before
    it is written, so the notes are written as confirmed."""
    count = kit.home.chronicle.replace(scroll, notes.splitlines())
    return f"Rewrote the {scroll} scroll: {count} note{'s' * (count != 1)}."
