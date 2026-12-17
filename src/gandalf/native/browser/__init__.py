"""browser: Gandalf's own browser, for sites with no runes yet. Looking is free, and so is ordinary
acting: clicking, typing, filling a form. A card appears only for something hard to undo: paying,
sending a message, posting, or deleting an account. The live view shows its page, and every
screenshot is kept and noted in the Record. Signing in is not a rune: to type a password, Gandalf
names the secret and the harness types it from the Strong Box, so he only ever learns whether it worked."""

import asyncio
import re
import time
from contextlib import suppress
from datetime import datetime
from types import SimpleNamespace
from urllib.parse import urlsplit

from playwright.async_api import Error, async_playwright

from ...bare import bare

NAME, SHOWN, LISTED = "browser", 12_000, 150
ACCEPTING = 120  # seconds an approved "accept the next dialog" lasts
OPENING = 0.5    # seconds a click waits to see whether it opened a tab: Chromium tells of one some 50 ms after
SPENT = 30       # seconds an approved payment or send also covers the confirm that follows it
AWAY = "Not done: nobody is watching, so the browser only looks."
REFUSED = "Not done: the user did not approve it."
# A button whose words are exactly one of these, or start with one of the phrases. "Pay" asks; "Payment methods" does not.
EXACT = {"pay", "purchase", "post", "publish", "tweet", "send", "send message", "send email", "send mail", "reply"}
PREFIXES = (
    "place your order", "place order", "buy now", "send money", "complete purchase", "complete order",
    "complete payment", "confirm payment", "pay now", "pay ", "purchase now",
    "delete my account", "delete your account", "delete the account", "delete account",
    "close my account", "close your account", "close the account", "close account",
    "deactivate my account", "deactivate your account", "deactivate the account", "deactivate account",
    "cancel my account", "cancel your account", "cancel the account", "cancel account",
    "reply ", "post ", "publish ", "tweet ",
)


async def page(kit, user: bool = False):
    """The browser's open tab, started on first use and closed with the threads. While the user has taken
    the browser over from the live view, Gandalf's runes wait their turn: user is True only for the user's own hands."""
    if NAME not in kit.sessions:
        playwright = await async_playwright().start()
        context = await playwright.chromium.launch_persistent_context(kit.home.profiles / NAME, headless=True, service_workers="block",
                                                                      accept_downloads=True, env=bare())
        context.set_default_timeout(15_000)
        session = kit.sessions[NAME] = SimpleNamespace(page=context.pages[0], held=False, answer=None, spent=None, dialogs=[],
                                                       posted=set(), opened=asyncio.Event())

        def watch(opened):
            async def met(dialog):
                with suppress(Error):  # the tab closed before its dialog was answered
                    await answer(session, opened, dialog)

            def sent(request):  # whether the tab's page came from a form sent to it, so reloading never sends it again
                if request.is_navigation_request() and request.frame == opened.main_frame:
                    (session.posted.add if request.method == "POST" else session.posted.discard)(opened)

            def closed(_):
                session.posted.discard(opened)
                if session.page is opened and (left := tabs_of(context)):
                    session.page = left[-1]

            opened.on("dialog", met)
            opened.on("request", sent)
            opened.on("close", closed)

        def follow(opened):  # a link that opens a new tab: the live view and Gandalf go with it, and back when it closes
            watch(opened)
            session.page = opened
            session.opened.set()

        watch(context.pages[0])
        context.on("page", follow)

        async def close():
            await context.close()
            await playwright.stop()

        if kit.later:
            kit.later(close)
    if kit.sessions[NAME].held and not user:
        raise ValueError("the user has taken over the browser; wait until they hand it back")
    return kit.sessions[NAME].page


def tabs_of(context) -> list:
    return [tab for tab in context.pages if not tab.is_closed()]


async def answer(session, at, dialog) -> None:
    """A page's alert, confirm or prompt. Each is dismissed unless an accept was approved for this site, and
    Gandalf is told of it after: a dialog stops the page until answered, so it can never wait for him."""
    if dialog.type == "beforeunload":  # "leave this page?": Gandalf asked to go, so he goes
        await dialog.accept()
        outcome = "left the page"
    elif dialog.type == "alert":
        await dialog.dismiss()
        outcome = "closed"
    elif session.held:  # the live view cannot show a dialog, and what Gandalf was allowed is not the user's to spend
        await dialog.dismiss()
        outcome = "dismissed while the user held the browser"
    else:
        message = " ".join(dialog.message.split())
        spent = session.spent
        if dire(message) and spent and time.monotonic() < spent.until and site(spent.url) == site(at.url):
            await dialog.accept()  # the confirm of a payment or send the user just approved
            session.spent = None
            outcome = "accepted"
        else:
            approved, session.answer = session.answer, None
            if approved and time.monotonic() < approved.until and site(approved.url) == site(at.url) and not dire(message):
                await (dialog.accept(approved.text) if dialog.type == "prompt" else dialog.accept())
                outcome = f"accepted, answering {approved.text!r}" if dialog.type == "prompt" and approved.text else "accepted"
            else:
                await dialog.dismiss()
                outcome = "dismissed"
    session.dialogs.append(f"{dialog.type} {' '.join(dialog.message.split())[:300]!r}, {outcome}")


def news(kit) -> str:
    """The dialogs the page showed since Gandalf last heard."""
    session = kit.sessions.get(NAME)
    if not session or not session.dialogs:
        return ""
    said, session.dialogs = session.dialogs, []
    return "\nThe page showed a dialog: " + "; ".join(said)


async def acted(kit, doing) -> bool:
    """Does something that may open a tab (a click, Enter), and follows the tab if it does: whether it did."""
    session = kit.sessions[NAME]
    session.opened.clear()
    await doing
    with suppress(TimeoutError):
        await asyncio.wait_for(session.opened.wait(), OPENING)
    return session.opened.is_set()


async def landed(kit, opened: bool = False) -> str:
    """Where the browser is now, once the page has loaded, and any dialog it showed on the way."""
    at = kit.sessions[NAME].page
    await at.wait_for_load_state()
    return f"{'That opened a new tab. ' if opened else ''}Now on {at.url}: {await at.title()}{news(kit)}"


def web(url: str) -> str:
    if urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"{url} is not a web address")
    return url


def site(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}"


CONTROLS = "input, select, textarea, [role=checkbox], [role=radio], [role=switch]"


async def control(found):
    """Words inside a label, such as the bold 'Express' in a delivery choice, stand for the label's control."""
    inside = found.locator("xpath=ancestor-or-self::label[1]").locator(CONTROLS)
    if not await found.evaluate("(n, controls) => n.matches(controls)", CONTROLS) and await inside.count():
        return inside.first
    return found


async def locate(at, target: str, field: bool = False):
    """The first thing that matches, and the frame it is in: a button or link by name, a field by label or
    placeholder, then any text, then a CSS selector. Exact words come first, then words that start with the
    target, then words that merely contain it: 'Boots' is the link named Boots, not the button 'Save Boots to
    wishlist', and 'State' is the list labelled 'State', not 'Country' showing United States. Each way searches
    the page itself, then its frames, so a labelled field in a frame comes before a paragraph that mentions it."""
    frames = [at.main_frame, *(frame for frame in at.frames if frame != at.main_frame and not frame.is_detached())]
    starting = re.compile(rf"^\s*{re.escape(target)}", re.IGNORECASE)

    def ways(words, exact: bool):
        return (lambda f: f.get_by_role("button", name=words, exact=exact), lambda f: f.get_by_role("link", name=words, exact=exact),
                lambda f: f.get_by_label(words, exact=exact), lambda f: f.get_by_placeholder(words, exact=exact),
                lambda f: f.get_by_text(words, exact=exact))

    for way in (*ways(target, True), *ways(starting, False), *ways(target, False), lambda f: f.locator(target)):
        for frame in frames:
            try:
                found = way(frame).first
                if await found.count():
                    return (await control(found) if field else found), frame
            except Error:
                continue
    raise ValueError(f"nothing on the page matches {target!r}")


def dire(words: str) -> bool:
    """Whether these words are a payment, a sent message, a post, or a deleted account."""
    text = " ".join(words.lower().split())
    if not text:
        return False
    if text in EXACT or any(text.startswith(prefix) for prefix in PREFIXES):
        return True
    return text.startswith("send ") and any(word in text.split() for word in ("message", "email", "mail"))


def checkout(url: str) -> bool:
    """Whether this address is a checkout or payment page, where submitting the form spends money."""
    path = urlsplit(url).path.lower().strip("/")
    parts = path.split("/") if path else []
    return any(part in {"checkout", "payment", "billing"} for part in parts) or path == "pay"


def bound(name: str, url: str) -> bool:
    """Whether a secret's site name is this page's host, so it can be typed with no card."""
    host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
    return bool(name) and name.lower() in host


def watching(kit) -> str | None:
    """A Signal Fire can look at a page and cannot change one: nobody is there to answer a card."""
    return AWAY if kit.door.away else None


async def allowed(kit, at, doing: str, frame=None) -> bool:
    """The card for a payment, a sent message, a post, or a deleted account. It names the page, and the frame's site."""
    where = at.url if frame in (None, at.main_frame) else f"{at.url}, inside a frame from {site(frame.url)}"
    return await kit.door.approve(f"Approve this in the browser?\n  {doing}\n  on {where}")


async def guard(kit, at, doing: str, frame=None, found=None, words: str = "", submits: bool = False) -> str | None:
    """None when the action may proceed. A fire never changes a page. Paying, sending, posting, deleting an
    account, and submitting a checkout or payment page ask, and that approval covers the confirm that follows."""
    if kit.door.away:
        return AWAY
    page_url = at.url if frame in (None, at.main_frame) else frame.url
    lines = [words]
    if found is not None:
        lines.append(await found.evaluate("n => (n.getAttribute('aria-label') || n.innerText || n.value || '').slice(0, 300)"))
        submits = submits or await found.evaluate("n => { const type = (n.getAttribute('type') || '').toLowerCase();"
                                                   " return (n.tagName === 'INPUT' && (type === 'submit' || type === 'image'))"
                                                   " || (n.tagName === 'BUTTON' && type !== 'button' && type !== 'reset' && !!n.form); }")
    if any(dire(line) for line in lines) or (submits and checkout(page_url)):
        if not await allowed(kit, at, doing, frame):
            return REFUSED
        kit.sessions[NAME].spent = SimpleNamespace(url=page_url, until=time.monotonic() + SPENT)
    return None


async def focus_commit(at) -> tuple[str, bool]:
    """What Enter or Space would set off: its words, and whether it submits the form it is in."""
    info = await at.evaluate("""() => {
      const n = document.activeElement;
      if (!n || n === document.body || n === document.documentElement) return {words: '', submits: false};
      const type = (n.getAttribute('type') || '').toLowerCase();
      const words = (n.getAttribute('aria-label') || n.innerText || n.value || '').trim().slice(0, 300);
      const self = (n.tagName === 'INPUT' && (type === 'submit' || type === 'image'))
        || (n.tagName === 'BUTTON' && type !== 'button' && type !== 'reset' && !!n.form);
      const form = n.form && ['INPUT', 'TEXTAREA', 'SELECT'].includes(n.tagName)
        && !!n.form.querySelector('button[type="submit"], input[type="submit"], button:not([type])');
      return {words, submits: !!(self || form)};
    }""")
    return info["words"], info["submits"]


async def kind(found) -> str:
    """What a control is: select, a type of input (text, checkbox, password, file...), or its role or tag."""
    return await found.evaluate("n => n.tagName === 'SELECT' ? 'select' : n.tagName === 'INPUT' ? (n.type || 'text').toLowerCase()"
                                " : (n.getAttribute('role') || n.tagName).toLowerCase()")


def yes(said: str) -> bool:
    said = said.strip().lower()
    if said in ("yes", "true", "on", "ticked", "checked", "tick", "check"):
        return True
    if said in ("no", "false", "off", "unticked", "unchecked", "untick", "uncheck"):
        return False
    raise ValueError(f"{said!r} is not yes or no")


async def option(found, wanted: str) -> tuple[str, str]:
    """The option in a list with these words or this value: its words and its value."""
    options = await found.evaluate("s => [...s.options].map(o => [o.label.trim(), o.value, o.disabled])")
    for label, value, disabled in options:
        if wanted.strip().lower() in (label.lower(), value.lower()):
            if disabled:
                raise ValueError(f"{label!r} cannot be chosen in this list")
            return label, value
    raise ValueError(f"the list has no option {wanted!r}; it has: {', '.join(label for label, _, _ in options[:40])}")


def checkable(what: str, on: bool) -> None:
    if what not in ("checkbox", "radio", "switch"):
        raise ValueError("it is not a checkbox, radio button or switch")
    if what == "radio" and not on:
        raise ValueError("a radio button is unticked by choosing another one")


async def ready(found, value: str):
    """How one control will be filled, checked before anything is asked: work() fills it. A list is chosen from,
    a box is ticked, a field is typed in. Passwords and files have runes of their own."""
    what = await kind(found)
    if what == "select":
        _, picked = await option(found, value)
        return lambda: found.select_option(value=picked)
    if what in ("checkbox", "radio", "switch"):
        on = yes(value)
        checkable(what, on)
        return lambda: found.set_checked(on)
    if what == "password":
        raise ValueError("a password field is filled with browser.type and the password's secret name")
    if what == "file":
        raise ValueError("a file field is filled with browser.upload")
    if what in ("button", "submit", "reset", "image", "a", "link"):
        raise ValueError("it is a button or link; click it with browser.click")
    return lambda: found.fill(value)


async def shot(kit, at) -> str:
    """A screenshot, kept in the home and noted in the Record."""
    path = kit.home.root / "shots" / f"{datetime.now():%Y%m%d-%H%M%S-%f}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    await at.screenshot(path=path, type="jpeg", quality=60)
    kit.home.record.note("browser_shot", url=at.url, shot=str(path))
    return str(path.relative_to(kit.home.root))
