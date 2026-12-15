from typing import Annotated

from .. import Kit, rune
from . import place, shown


@rune("write")
async def write(kit: Kit, path: Annotated[str, "the file's path in the workspace"],
                text: Annotated[str, "the whole new content of the file"]) -> str:
    """Write a text file in your workspace, making it or replacing what it held."""
    where = place(kit, path)
    where.parent.mkdir(parents=True, exist_ok=True)
    where.write_text(text)
    return f"Wrote {shown(kit, where)} ({len(text)} characters)."
