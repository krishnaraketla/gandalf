from typing import Annotated

from .. import Kit, rune
from . import place, shown


@rune("write")
async def move(kit: Kit, path: Annotated[str, "the file or folder to move"],
               to: Annotated[str, "where it goes, in the workspace"]) -> str:
    """Move or rename a file or folder in your workspace."""
    where, there = place(kit, path), place(kit, to)
    if there.exists():
        raise ValueError(f"{shown(kit, there)} already exists")
    there.parent.mkdir(parents=True, exist_ok=True)
    where.rename(there)
    return f"Moved {shown(kit, where)} to {shown(kit, there)}."
