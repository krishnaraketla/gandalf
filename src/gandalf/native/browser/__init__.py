"""browser: Gandalf's own browser, for sites with no runes yet. Reads are free; clicking and typing
ask first. The live view shows its page, and every screenshot is kept and noted in the Record.
Signing in is not a rune: to type a password, Gandalf names the secret and the harness types it from
the Strong Box, so he only ever learns whether it worked."""

from datetime import datetime
from types import SimpleNamespace
from urllib.parse import urlsplit

from playwright.async_api import Error, async_playwright

from ...bare import bare

NAME, SHOWN = "browser", 12_000


async def page(kit):
    """The browser's one page, opened on first use and closed with the threads."""
    if NAME not in kit.sessions:
        playwright = await async_playwright().start()
        context = await playwright.chromium.launch_persistent_context(kit.home.profiles / NAME, headless=True, service_workers="block", env=bare())
        context.set_default_timeout(15_000)
        kit.sessions[NAME] = SimpleNamespace(page=context.pages[0])

        async def close():
            await context.close()
            await playwright.stop()

        if kit.later:
            kit.later(close)
    return kit.sessions[NAME].page


def web(url: str) -> str:
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"{url} is not a web address")
    return url


async def find(at, target: str):
    """The first thing on the page that matches: a button or link by name, a field by label or
    placeholder, then any text, then a CSS selector."""
    for way in (lambda: at.get_by_role("button", name=target), lambda: at.get_by_role("link", name=target),
                lambda: at.get_by_label(target), lambda: at.get_by_placeholder(target),
                lambda: at.get_by_text(target), lambda: at.locator(target)):
        try:
            found = way().first
            if await found.count():
                return found
        except Error:
            continue
    raise ValueError(f"nothing on the page matches {target!r}")


async def allowed(kit, at, doing: str) -> bool:
    """Clicking and typing ask first, and the card says which page it happens on."""
    return await kit.door.approve(f"Approve this in the browser?\n  {doing}\n  on {at.url}")


async def shot(kit, at) -> str:
    """A screenshot, kept in the home and noted in the Record."""
    path = kit.home.root / "shots" / f"{datetime.now():%Y%m%d-%H%M%S-%f}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    await at.screenshot(path=path, type="jpeg", quality=60)
    kit.home.record.note("browser_shot", url=at.url, shot=str(path))
    return str(path.relative_to(kit.home.root))
