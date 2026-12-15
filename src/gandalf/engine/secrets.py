"""Secrets in runes. The harness fetches them and types them itself; no caller ever supplies or sees one."""

import re

from playwright.async_api import Error as BrowserError
from playwright.async_api import Locator, Page

from ..errors import RuneFailed
from .rune import Rune, Step
from .safety import inside
from .session import Session


def named(step: Step, rune: Rune) -> set[str]:
    """The secrets a step's value asks for."""
    return set(re.findall(r"\{(\w+)\}", step.value)) & set(rune.secrets)


async def unlock(rune: Rune, session: Session) -> dict[str, str]:
    """Each secret the rune needs: from the Strong Box, or failing that from the user at the Keyhole."""
    found = {}
    for name, what in rune.secrets.items():
        found[name] = session.strongbox.get(rune.app, name) or await session.keyhole.ask(rune.app, name, what)
        if not found[name]:
            raise RuneFailed(f"the Strong Box has no {name} for {rune.app}, and none was entered at the Keyhole")
    return found


async def type_secret(field: Locator, page: Page, base_url: str, step: Step, secret: str) -> None:
    """A secret goes only into a password field on the app's own site, and never into an error message."""
    if not inside(page.url, base_url) or await field.get_attribute("type") != "password":
        raise RuneFailed(f"a secret may only be typed into a password field on {base_url}: {step.target}")
    try:
        await field.fill(secret)
    except BrowserError:
        raise RuneFailed(f"could not fill {step.target}") from None
