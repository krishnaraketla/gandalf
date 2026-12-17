from typing import Annotated

from .. import Kit, rune
from . import REFUSED, allowed, bound, locate, page, watching


@rune("asks")  # a stored secret is typed with no card when its site name is the page's host, and asks otherwise
async def type(kit: Kit, target: Annotated[str, "the field's label, placeholder, or a CSS selector"],
               text: Annotated[str, "what to type; empty when typing a secret"],
               secret: Annotated[str, "for a password or key: its name as site/name, such as bookshelf/password; the harness types it from the Strong Box and you never see it. Otherwise empty"]) -> str:
    """Type into a field on the open page. Ordinary text never asks. A secret from the Strong Box is typed with no
    card when its site name is part of the page's address, and asks otherwise, so it is never typed into the wrong site."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    field, frame = await locate(at, target, field=True)
    if not secret:
        await field.fill(text)
        return f"Typed into {target!r}."
    site, _, name = secret.partition("/")
    url = at.url if frame in (None, at.main_frame) else frame.url
    if not bound(site, url) and not await allowed(kit, at, f"type {site_name(secret)} from the Strong Box into {target!r}", frame):
        return REFUSED
    value = kit.home.strongbox.get(site, name) or await kit.door.ask(site, name, f"{site}'s {name}, for the browser")
    if not value:
        return f"Not done: there is no {name} for {site} in the Strong Box."
    kit.home.strongbox.put(site, name, value)
    await field.fill(value)
    return f"Typed {site}'s {name} from the Strong Box into {target!r}."


def site_name(secret: str) -> str:
    site, _, name = secret.partition("/")
    return f"{site}'s {name}"
