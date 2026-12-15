"""Hold a rune to its checks. Each check keeps trying until the page settles or patience runs out."""

from urllib.parse import unquote_plus

from playwright.async_api import Page, expect
from playwright.async_api import TimeoutError as BrowserTimeout

from ..errors import RuneFailed
from .locator import find
from .rune import Check


async def verify(check: Check, page: Page, targets: dict[str, list[str]], inputs: dict[str, str]) -> None:
    value = check.value.format(**inputs)
    try:
        if check.that == "url_contains":
            await page.wait_for_url(lambda url: value.lower() in unquote_plus(url).lower())
            return
        found = await find(page, targets[check.target])
        if check.that == "visible":
            await expect(found.first).to_be_visible()
        elif check.that == "text_contains":
            await expect(found.first).to_contain_text(value, ignore_case=True)
        else:
            await expect(found.nth(int(value) - 1)).to_be_attached()
    except (AssertionError, BrowserTimeout, RuneFailed, ValueError):
        raise RuneFailed(" ".join(filter(None, ["check failed:", check.that, check.target, value]))) from None
