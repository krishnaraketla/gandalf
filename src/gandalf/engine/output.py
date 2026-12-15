"""Read a rune's output off the page: one record, or one record per row."""

from playwright.async_api import Locator, Page

from .locator import find
from .rune import Output


async def read(output: Output, page: Page, targets: dict[str, list[str]]) -> dict | list[dict]:
    if not output.rows:
        return await record(page, output, targets)
    rows = await find(page, targets[output.rows])
    return [await record(row, output, targets) for row in await rows.all()]


async def record(scope: Page | Locator, output: Output, targets: dict[str, list[str]]) -> dict[str, str]:
    values = {}
    for name, pick in output.fields.items():
        element = (await find(scope, targets[pick.target])).first
        text = await element.get_attribute(pick.attr) if pick.attr else await element.inner_text()
        values[name] = (text or "").strip()
    return values
