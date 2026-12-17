from typing import Annotated

from .. import Kit, rune


@rune("read")
async def check(kit: Kit, companion: Annotated[str, "a companion's id, from fellowship.send; empty to list them all"]) -> str:
    """Check on companions: list them, or see one's state, the runes it has cast so far, and its answer once done."""
    companions = {id: job for id, job in kit.jobs.items() if job.kind == "companion"}
    if not companion:
        return "\n".join(job.line() for job in companions.values()) or "No companions have been sent."
    if companion not in companions:
        raise ValueError(f"there is no companion {companion}; list them with fellowship.check")
    job = companions[companion]
    cast = f"{len(job.steps)} casts so far" + (f", the last: {', '.join(job.steps[-5:])}" if job.steps else "")
    return f"{job.line()}\n{cast}" + (f"\nIts answer: {job.outcome}" if job.outcome else "")
