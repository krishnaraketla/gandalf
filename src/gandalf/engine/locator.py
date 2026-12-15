"""Find elements through layered selectors, so one changed attribute does not break a rune."""

from functools import reduce

from playwright.async_api import Locator, Page
from playwright.async_api import TimeoutError as BrowserTimeout

from ..errors import RuneFailed


async def find(scope: Page | Locator, selectors: list[str]) -> Locator:
    """Wait until any selector matches, then return the most trusted one that does."""
    layers = [scope.locator(selector) for selector in selectors]
    try:
        await reduce(Locator.or_, layers).first.wait_for(state="attached")
    except BrowserTimeout:
        raise RuneFailed(f"nothing on the page matches {selectors}") from None
    for layer in layers:
        if await layer.count():
            return layer
    raise RuneFailed(f"the page changed while looking for {selectors}")
