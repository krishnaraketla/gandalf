from typing import Annotated

from .. import Kit, rune
from . import place, shown


@rune("write")
async def edit(kit: Kit, path: Annotated[str, "the file's path in the workspace"],
               old: Annotated[str, "the exact text to replace; it must occur exactly once"],
               new: Annotated[str, "the text to put in its place"]) -> str:
    """Change one part of a text file in your workspace."""
    where = place(kit, path)
    text = where.read_text()
    if text.count(old) != 1:
        raise ValueError(f"the text to replace occurs {text.count(old)} times in {shown(kit, where)}, not once")
    where.write_text(text.replace(old, new))
    return f"Edited {shown(kit, where)}."
