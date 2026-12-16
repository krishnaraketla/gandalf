"""The caster: run a rune's steps, hold it to its checks, and return what it read."""

import asyncio
import time

from playwright.async_api import Error as BrowserError

from .. import watch
from ..errors import RuneFailed
from .checks import verify
from .output import read
from .rune import Rune
from .secrets import unlock
from .session import Session
from .steps import perform


async def cast(rune: Rune, session: Session, **inputs) -> dict | list[dict]:
    """Every cast lands in the Record. A failure is always a RuneFailed, never a wrong answer."""
    inputs = {name: str(value) for name, value in inputs.items()}
    started = time.monotonic()
    with watch.span(f"cast {rune.name}", **{"gandalf.engine.app": rune.app, "gandalf.engine.rune": rune.name}):
        try:
            result = await _cast(rune, session, inputs)
        except (RuneFailed, BrowserError) as problem:
            why = str(problem).splitlines()[0]
            session.record.note("rune_cast", rune=rune.name, app=rune.app, ok=False, why=why, inputs=inputs)
            raise RuneFailed(f"{rune.name}: {why}") from None
    seconds = round(time.monotonic() - started, 2)
    session.record.note("rune_cast", rune=rune.name, app=rune.app, ok=True, seconds=seconds, inputs=inputs)
    return result


async def _cast(rune: Rune, session: Session, inputs: dict[str, str]) -> dict | list[dict]:
    if missing := [name for name in rune.inputs if not inputs.get(name, "").strip()]:
        raise RuneFailed(f"missing inputs: {missing}")
    if rune.kind == "write":
        await ask_first(rune, session, inputs)
    secrets = await unlock(rune, session)
    await asyncio.sleep(session.app.pace)
    for step in rune.steps:
        await perform(step, rune, session.page, session.app.base_url, inputs, secrets)
    for check in rune.checks:
        await verify(check, session.page, rune.targets, inputs)
    for name, secret in secrets.items():
        session.strongbox.put(rune.app, name, secret)  # a secret is kept only once it has worked
    return await read(rune.output, session.page, rune.targets) if rune.output else {}


async def ask_first(rune: Rune, session: Session, inputs: dict[str, str]) -> None:
    """Writes stop at the approval gate, showing exactly what would be done."""
    details = "\n".join(f"  {name}: {value}" for name, value in inputs.items())
    approved = await session.gate.approve(f"{rune.app}: {rune.name} ({rune.description})\n{details}")
    session.record.note("approval", rune=rune.name, app=rune.app, inputs=inputs, approved=approved)
    if not approved:
        raise RuneFailed("the user did not approve this write")
