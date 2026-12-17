from .. import Kit, rune
from . import NAME, landed, page


@rune("read")
async def reload(kit: Kit) -> str:
    """Load the open page again, to see it as it is now. A page that came from sending a form is fetched again, never sent again."""
    at = await page(kit)
    if at in kit.sessions[NAME].posted:
        await at.goto(at.url)
    else:
        await at.reload()
    return f"Reloaded. {await landed(kit)}"
