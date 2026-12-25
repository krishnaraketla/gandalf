import asyncio
from contextlib import AsyncExitStack
from dataclasses import replace
from typing import Annotated

from mcp import Client

from ...agent.gandalf import Gandalf
from ...gate import Doorkeeper
from .. import Job, Kit, found, job_id, rune, serve, tell
from . import AT_ONCE, MOVES, Labelled


@rune("read")  # sending costs nothing of the user's; every write the companion makes still asks
async def send(kit: Kit, task: Annotated[str, "the whole task, written to stand alone: what to do, what to hand back, and anything it must know from this chat"]) -> str:
    """Send a companion off with a self-contained task. It works in the background through the same runes, while you
    and the user carry on; its answer comes to the user's chat when it is done. Check on it with fellowship.check."""
    if not kit.summon:
        raise ValueError("there is no mind here to send a companion with")
    if sum(job.kind == "companion" and job.state == "running" for job in kit.jobs.values()) >= AT_ONCE:
        raise ValueError(f"{AT_ONCE} companions are already at work; wait for one, or stop one")
    job = Job(job_id("companion"), "companion", task, kit.door.chat or "")
    who = f"Companion {job.id}"
    door = Doorkeeper(Labelled(kit.door.gate, who), kit.door.keyhole)

    async def work() -> None:
        try:
            async with AsyncExitStack() as stack:
                # its own native threads, which ask at its own door; apps' threads are shared with Gandalf
                own = replace(kit, door=door, threads={})
                own.threads.update({name: thread for name, thread in kit.threads.items() if name not in found()})
                for name in found().keys() - {"fellowship"}:  # a companion sends no companions of its own
                    own.threads[name] = await stack.enter_async_context(Client(serve(name, own)))
                async with door.turn(away=kit.door.away, chat=job.chat):
                    async for event in Gandalf(kit.summon(), own.threads, kit.home, door, moves=MOVES).hear(task, f"companion {job.id}"):
                        if event["type"] == "cast":
                            job.steps.append(event["rune"])
                        elif event["type"] == "say" and not event.get("next_steps"):
                            job.outcome = event["text"]
            job.state = "done"
        except asyncio.CancelledError:
            job.state, job.outcome = "stopped", job.outcome or "stopped before it finished"
            raise
        except Exception as problem:  # a companion's failure is told to the user, never raised into Gandalf's turn
            job.state, job.outcome = "failed", f"{type(problem).__name__}: {problem}"
        kit.home.record.note("companion", id=job.id, task=task, state=job.state, steps=len(job.steps))
        await tell(kit, {"type": "done", "name": who, "text": job.outcome, "chat": job.chat})

    job.task = asyncio.create_task(work())

    async def stop() -> None:
        job.task.cancel()
        await asyncio.gather(job.task, return_exceptions=True)

    job.stop = stop
    kit.jobs[job.id] = job
    if kit.later:
        kit.later(stop)
    kit.home.record.note("companion_sent", id=job.id, task=task)
    return f"Sent {who}. It works in the background; its answer comes to the chat. Carry on with the user."
