from typing import Annotated

from .. import Kit, rune


@rune("write")
async def stop(kit: Kit, job: Annotated[str, "the background command's id, from shell.start or shell.check"]) -> str:
    """Stop a background command, and everything it started."""
    found = kit.jobs.get(job)
    if not found or found.kind != "command":
        raise ValueError(f"there is no background command {job}; list them with shell.check")
    if found.state != "running":
        return f"{job} had already ended: {found.outcome}."
    await found.stop()
    return f"Stopped {job}."
