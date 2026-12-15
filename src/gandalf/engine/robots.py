"""robots.txt: the Explorer walks links on its own, so it keeps to the site's rules for robots."""

from collections.abc import Callable
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

from playwright.async_api import Error as BrowserError
from playwright.async_api import Page


async def rules(page: Page, base_url: str) -> Callable[[str], bool]:
    """A test for whether robots may open a URL. A site with no robots.txt allows everything."""
    parser = RobotFileParser()
    try:
        response = await page.request.get(urljoin(base_url, "/robots.txt"))
        parser.parse((await response.text()).splitlines() if response.ok else [])
    except BrowserError:
        parser.parse([])  # unreachable: the page loads that follow will fail loudly on their own
    return lambda url: parser.can_fetch("*", url)
