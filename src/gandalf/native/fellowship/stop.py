from typing import Annotated

from .. import Kit, rune


@rune("read")  # it only ends Gandalf's own work; what the companion already did stays done
async def stop(kit: Kit, companion: Annotated[str, "the companion's id, from fellowship.send or fellowship.check"]) -> str:
    """Call a companion back before it finishes. What it has already done stays done."""
    job = kit.jobs.get(companion)
    if not job or job.kind != "companion":
        raise ValueError(f"there is no companion {companion}; list them with fellowship.check")
    if job.state != "running":
        return f"{companion} had already finished: {job.state}."
    await job.stop()
    return f"Called {companion} back."
