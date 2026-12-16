"""Perform one step of a rune in the browser."""

import re
from contextlib import suppress
from urllib.parse import quote_plus, urljoin

from playwright.async_api import Page
from playwright.async_api import TimeoutError as BrowserTimeout

from .. import watch
from ..errors import RuneFailed
from .locator import find
from .observer import describe
from .refusal import heed
from .rune import Rune, Step
from .safety import inside
from .secrets import named, type_secret


async def perform(step: Step, rune: Rune, page: Page, base_url: str, inputs: dict[str, str],
                  secrets: dict[str, str] = {}) -> None:
    """Measured as its own span: the action, whether its target was found, and how long it took."""
    with watch.span(f"step {step.do}", **{"gandalf.engine.step.action": step.do}) as span:
        await act(step, rune, page, base_url, inputs, secrets, span)


async def act(step: Step, rune: Rune, page: Page, base_url: str, inputs: dict[str, str],
              secrets: dict[str, str], span) -> None:
    if step.do == "goto":
        heed(await page.goto(address(base_url, step.value, inputs)))
        return
    if step.do == "reload":
        heed(await page.reload())
        return
    span.set_attribute("gandalf.engine.step.found", False)  # until find returns; it raises on a miss
    target = (await find(page, rune.targets[step.target])).first
    span.set_attribute("gandalf.engine.step.found", True)
    if named(step, rune):
        return await type_secret(target, page, base_url, step, step.value.format(**inputs, **secrets))
    value = step.value.format(**inputs)
    if step.do == "fill":
        await target.fill(value)
        return
    if rune.kind == "read" and (await describe(target)).kind == "write":
        raise RuneFailed(f"a read rune may not {step.do} a write control: {step.target}")
    if step.do == "click":
        await target.click()
    elif step.do == "press":
        await target.press(value)
    else:
        await target.select_option(value)
    await settle(page)


def address(base_url: str, template: str, inputs: dict[str, str]) -> str:
    """Where a goto leads. It may never leave the app's own site."""
    whole = re.fullmatch(r"\{(\w+)\}", template)
    path = inputs[whole[1]] if whole else template.format(**{k: quote_plus(v) for k, v in inputs.items()})
    url = urljoin(base_url, path)
    if not inside(url, base_url):
        raise RuneFailed(f"{url} is outside {base_url}")
    return url


async def settle(page: Page) -> None:
    """Let whatever the last action started (a navigation, a request) finish."""
    await page.wait_for_timeout(150)
    with suppress(BrowserTimeout):
        await page.wait_for_load_state("networkidle", timeout=3000)
