from typing import Annotated

from .. import Kit, rune
from . import place, shown


@rune("read")
async def list(kit: Kit, path: Annotated[str, "a folder in the workspace; empty for the workspace itself"]) -> str:
    """List what is in a folder of your workspace."""
    where = place(kit, path)
    lines = [f"{shown(kit, item)}{'/' if item.is_dir() else f'  ({item.stat().st_size} bytes)'}"
             for item in sorted(where.iterdir()) if not item.name.startswith(".")]
    return "\n".join(lines) or f"{shown(kit, where)} is empty."
