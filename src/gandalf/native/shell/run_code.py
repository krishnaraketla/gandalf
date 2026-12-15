from typing import Annotated

from .. import Kit, rune
from ..files import place
from . import python, sandboxed


@rune("write")
async def run_code(kit: Kit, code: Annotated[str, "a Python snippet; print what you want to see"]) -> str:
    """Run Python in the sandbox, with the packages installed in your workspace."""
    snippet = place(kit, ".gandalf/snippet.py")
    snippet.parent.mkdir(exist_ok=True)
    snippet.write_text(code)
    return await sandboxed(kit, str(python(kit)), str(snippet))
