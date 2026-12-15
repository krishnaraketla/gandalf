"""Break a rune on purpose. Each breakage returns what went wrong, or None if the rune held up.

A rune that fails loudly is fine. A rune that fails silently is rejected.
"""

import asyncio

from ..engine.rune import Rune
from ..engine.session import Session
from ..errors import RuneFailed


async def empty_input(once, rune: Rune, session: Session) -> str | None:
    if not rune.inputs:
        return None
    try:
        await once(**dict.fromkeys(rune.inputs, ""))
    except RuneFailed:
        return None
    return "accepted empty inputs instead of failing"


async def wrong_screen(once, rune: Rune, session: Session) -> str | None:
    await session.page.goto("about:blank")
    return await survives(once, rune)


async def slow_network(once, rune: Rune, session: Session) -> str | None:
    async def delay(route):
        await asyncio.sleep(0.3)
        await route.continue_()

    await session.page.route("**/*", delay)
    try:
        return await survives(once, rune)
    finally:
        await session.page.unroute("**/*", delay)


async def open_elsewhere(once, rune: Rune, session: Session) -> str | None:
    other = await session.page.context.new_page()
    await other.goto(session.app.base_url)
    try:
        return await survives(once, rune)
    finally:
        await other.close()


async def survives(once, rune: Rune) -> str | None:
    try:
        await once(**rune.trials[0])
    except RuneFailed as failure:
        return str(failure)


BREAKAGES = {
    "read": [empty_input, wrong_screen, slow_network, open_elsewhere],
    "write": [empty_input],  # a write is cast for real only with approval, so it is not replayed under stress
}
