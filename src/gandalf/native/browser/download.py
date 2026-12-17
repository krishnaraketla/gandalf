from pathlib import Path
from typing import Annotated

from playwright.async_api import TimeoutError as Late

from .. import Kit, rune
from ..files import made, place, shown
from . import locate, page, watching

WAITED = 30_000  # ms for the click to start a download


def unused(where: Path) -> Path:
    """The path, or the same name with a number when a file is already there: a download never replaces a file."""
    number, free = 2, where
    while free.exists():
        free, number = where.with_name(f"{where.stem} ({number}){where.suffix}"), number + 1
    return free


@rune("asks")  # the card shows what is clicked, the page, and that a file comes into the workspace
async def download(kit: Kit, target: Annotated[str, "the link or button that downloads the file: its words, or a CSS selector"]) -> str:
    """Download a file the open page offers, into the workspace's downloads folder, by clicking its link or button."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    found, _ = await locate(at, target)
    try:
        async with at.expect_download(timeout=WAITED) as waiting:
            await found.click()
        got = await waiting.value
    except Late:
        raise ValueError(f"clicking {target!r} started no download") from None
    if problem := await got.failure():
        raise ValueError(f"the download failed: {problem}")
    name = Path(got.suggested_filename).name.lstrip(".") or "download"
    where = unused(place(kit, f"downloads/{name}"))
    where.parent.mkdir(parents=True, exist_ok=True)
    await got.save_as(where)
    kit.home.record.note("browser_download", url=got.url, file=shown(kit, where))
    return f"Downloaded {shown(kit, where)} ({where.stat().st_size:,} bytes) {made(kit, where)}"
