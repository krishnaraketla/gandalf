import asyncio
from typing import Annotated

from .. import Job, Kit, job_id, rune, tell
from ..files import place
from . import LONGEST, RUNNING, end, spawn, tail


@rune("write")
async def start(kit: Kit, command: Annotated[str, "a shell command to keep running in the background, in your workspace"]) -> str:
    """Start a shell command in the background, in the sandbox: no network, writes only in your workspace,
    stopped after four hours. You and the user carry on talking while it runs; check on it with shell.check.
    The user's chat is told when it ends."""
    if sum(job.kind == "command" and job.state == "running" for job in kit.jobs.values()) >= RUNNING:
        raise ValueError(f"{RUNNING} commands are already running in the background; stop one or wait")
    job = Job(job_id("command"), "command", command, kit.door.chat or "")
    log = place(kit, f".gandalf/jobs/{job.id}.log")
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("wb") as out:
        process = await spawn(kit, "/bin/zsh", "-c", command, out=out)

    async def wait() -> None:
        try:
            code = await asyncio.wait_for(process.wait(), LONGEST)
            job.state, job.outcome = ("done" if code == 0 else "failed"), f"exit {code}"
        except TimeoutError:
            await end(process)
            job.state, job.outcome = "stopped", f"stopped after {LONGEST // 3600} hours"
        except asyncio.CancelledError:
            await end(process)
            job.state, job.outcome = "stopped", job.outcome or "stopped"
            raise
        kit.home.record.note("job", id=job.id, command=command, outcome=job.outcome)
        await tell(kit, {"type": "done", "name": f"Background job {job.id}", "chat": job.chat,
                         "text": f"`{command[:120]}` ended: {job.outcome}.\n{tail(log, 400).strip()}"})

    job.task = asyncio.create_task(wait())

    async def stop() -> None:
        job.outcome = "stopped by Gandalf"
        job.task.cancel()
        await asyncio.gather(job.task, return_exceptions=True)

    job.stop = stop
    kit.jobs[job.id] = job
    if kit.later:
        kit.later(stop)
    kit.home.record.note("job_started", id=job.id, command=command)
    return f"Started {job.id} in the background. Its output goes to .gandalf/jobs/{job.id}.log; check on it with shell.check."
