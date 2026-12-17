from typing import Annotated

from .. import Kit, rune
from ..files import place
from . import tail


@rune("read")
async def check(kit: Kit, job: Annotated[str, "a background command's id, from shell.start; empty to list them all"]) -> str:
    """Check on background commands: list them, or see one's state and the last of what it printed."""
    commands = {id: found for id, found in kit.jobs.items() if found.kind == "command"}
    if not job:
        return "\n".join(found.line() for found in commands.values()) or "No commands have been started in the background."
    if job not in commands:
        raise ValueError(f"there is no background command {job}; list them with shell.check")
    found = commands[job]
    said = tail(place(kit, f".gandalf/jobs/{job}.log")).rstrip() or "(nothing printed yet)"
    return f"{found.line()}{f' ({found.outcome})' if found.outcome else ''}\n{said}"
