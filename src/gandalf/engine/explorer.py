"""The Explorer: walk an unknown app and map its screens, without ever pressing anything that writes.

It only ever opens addresses: the user's seed pages, safe links that robots.txt allows, and search
forms answered with a probe word.
"""

import asyncio
from collections import deque
from urllib.parse import urljoin

from playwright.async_api import Error as BrowserError

from .. import watch
from ..errors import SiteRefused
from .atlas import Atlas, pattern
from .observer import observe
from .refusal import heed
from .robots import rules
from .safety import inside, safe_urls
from .session import Session


async def explore(session: Session, budget: int = 12) -> Atlas:
    page, app = session.page, session.app
    atlas = Atlas(app=app.name, base_url=app.base_url)
    starts = [urljoin(app.base_url, seed) for seed in app.seeds] + [app.base_url]
    queue, queued = deque(url for url in starts if inside(url, app.base_url)), {pattern(url) for url in starts}
    allowed = await rules(page, app.base_url)
    with watch.span(f"explore {app.name}", **{"gandalf.engine.app": app.name}) as span:
        steps = failures = 0
        while queue and len(atlas.screens) < budget:
            url, steps = queue.popleft(), steps + 1
            with watch.span("visit") as visit:  # one page: its load time, or its failure
                try:
                    heed(await page.goto(url))
                except BrowserError as problem:
                    watch.fail(visit)
                    failures += 1
                    session.record.note("explore_failed", app=app.name, url=url, why=str(problem))
                    continue
                await asyncio.sleep(app.pace)
                sighting = await observe(page)
            if not inside(sighting.url, app.base_url):
                continue  # redirected off the site, for example to a sign-in page elsewhere
            atlas.screens.setdefault(pattern(sighting.url), sighting)
            session.record.note("explored", app=app.name, url=sighting.url)
            for next_url in safe_urls(sighting, app.base_url, app.probes, allowed):
                if pattern(next_url) not in queued:
                    queued.add(pattern(next_url))
                    queue.append(next_url)
        span.set_attributes({"gandalf.engine.pages": len(atlas.screens), "gandalf.engine.steps": steps,
                             "gandalf.engine.failures": failures})
        if not atlas.screens:
            raise SiteRefused(f"could not open any page of {app.base_url}")
    return atlas
