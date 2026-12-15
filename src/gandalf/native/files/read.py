from typing import Annotated

from .. import Kit, rune
from . import SHOWN, place


@rune("read")
async def read(kit: Kit, path: Annotated[str, "the file's path in the workspace"]) -> str:
    """Read a text file in your workspace."""
    text = place(kit, path).read_text(errors="replace")
    return text[:SHOWN] + (f"\n[... {len(text) - SHOWN} more characters]" if len(text) > SHOWN else "")
