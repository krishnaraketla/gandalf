from typing import Annotated

from .. import Kit, rune
from . import allowed, find, page


@rune("asks")  # the card shows the page's address, so a secret is never typed into the wrong site
async def type(kit: Kit, target: Annotated[str, "the field's label, placeholder, or a CSS selector"],
               text: Annotated[str, "what to type; empty when typing a secret"],
               secret: Annotated[str, "for a password or key: its name as site/name, such as bookshelf/password; the harness types it from the Strong Box and you never see it. Otherwise empty"]) -> str:
    """Type into a field on the open page."""
    at = await page(kit)
    field = await find(at, target)
    doing = f"type {site_name(secret)} from the Strong Box into {target!r}" if secret else f"type {text!r} into {target!r}"
    if not await allowed(kit, at, doing):
        return "Not done: the user did not approve it."
    if not secret:
        await field.fill(text)
        return f"Typed into {target!r}."
    site, _, name = secret.partition("/")
    value = kit.home.strongbox.get(site, name) or await kit.door.ask(site, name, f"{site}'s {name}, for the browser")
    if not value:
        return f"Not done: there is no {name} for {site} in the Strong Box."
    kit.home.strongbox.put(site, name, value)
    await field.fill(value)
    return f"Typed {site}'s {name} from the Strong Box into {target!r}."


def site_name(secret: str) -> str:
    site, _, name = secret.partition("/")
    return f"{site}'s {name}"
