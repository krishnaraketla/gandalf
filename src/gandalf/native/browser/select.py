from typing import Annotated

from .. import Kit, rune
from . import kind, landed, locate, option, page, watching


@rune("asks")  # the card shows the list, the option and the page
async def select(kit: Kit, target: Annotated[str, "the list's label, or a CSS selector"],
                 choice: Annotated[str, "the option to choose, by its words as shown"]) -> str:
    """Choose an option in a drop-down list on the open page. A list that is not a real drop-down (one drawn by the
    page) is opened with browser.click, and its option clicked."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    found, _ = await locate(at, target, field=True)
    if await kind(found) != "select":
        raise ValueError(f"{target!r} is not a drop-down list; click it, then click the option")
    label, value = await option(found, choice)
    await found.select_option(value=value)
    return f"Chose {label!r} in {target!r}. {await landed(kit)}"
