from typing import Annotated

from .. import Kit, rune
from . import sandboxed


@rune("write")
async def run(kit: Kit, command: Annotated[str, "a shell command, run in your workspace"]) -> str:
    """Run a shell command in a sandbox: in your workspace, with no network, stopped after a minute."""
    return await sandboxed(kit, "/bin/zsh", "-c", command)
