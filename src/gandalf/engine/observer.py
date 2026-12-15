"""The Observer: turn a live page into something Gandalf can reason about."""

from pathlib import Path

from playwright.async_api import Locator, Page

from .atlas import Control, Sighting
from .safety import kind_of

HERE = Path(__file__).parent
DESCRIBE = (HERE / "describe.js").read_text()
OBSERVE = (HERE / "observe.js").read_text()


async def observe(page: Page) -> Sighting:
    sighting = Sighting(**await page.evaluate(f"({OBSERVE})({DESCRIBE})"))
    for control in sighting.controls:
        control.kind = kind_of(control)
    return sighting


async def describe(element: Locator) -> Control:
    control = Control(**await element.evaluate(DESCRIBE))
    control.kind = kind_of(control)
    return control
