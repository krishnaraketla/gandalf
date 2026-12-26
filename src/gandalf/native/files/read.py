from asyncio import to_thread
from typing import Annotated

from .. import Kit, rune
from . import SHOWN, place
from .text import text


@rune("read")
async def read(kit: Kit, path: Annotated[str, "the file's path in the workspace"]) -> str:
    """Read the words of a file in your workspace: text, code, a PDF, or a Word, Excel or PowerPoint file."""
    said = await to_thread(text, place(kit, path))
    return said[:SHOWN] + (f"\n[... {len(said) - SHOWN} more characters]" if len(said) > SHOWN else "")
