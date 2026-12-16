"""A session: one browser page on one app, with the gate and the Record at hand."""

from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from pathlib import Path

from playwright.async_api import Page, async_playwright, expect

from ..app import App
from ..bare import bare
from ..gate import Gate
from ..keyhole import ClosedKeyhole, Keyhole
from ..seeing_stone import Record
from ..strongbox import MemoryStrongbox, Strongbox


@dataclass
class Session:
    page: Page
    app: App
    gate: Gate
    record: Record
    strongbox: Strongbox | MemoryStrongbox = field(default_factory=MemoryStrongbox)
    keyhole: Keyhole = field(default_factory=ClosedKeyhole)


@asynccontextmanager
async def open_session(app: App, gate: Gate, record: Record, profile: Path, headless: bool = True, **vault):
    """Open the app's own browser. The profile folder keeps cookies, so a sign-in survives.
    vault may name the strongbox and the keyhole; without them, runes that need secrets fail."""
    async with async_playwright() as playwright:
        # Service workers are blocked so a site's offline page can never stand in for the real one.
        context = await playwright.chromium.launch_persistent_context(
            profile, headless=headless, service_workers="block", env=bare())
        context.set_default_timeout(app.patience * 1000)
        context.set_default_navigation_timeout(30_000)
        expect.set_options(timeout=app.patience * 1000)
        try:
            yield Session(context.pages[0], app, gate, record, **vault)
        finally:
            await context.close()
