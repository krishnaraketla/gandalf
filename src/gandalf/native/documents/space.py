import re
from typing import Annotated

from .. import Kit, rune
from ..files import place
from . import inline


@rune("write")
async def space(kit: Kit, name: Annotated[str, "a short plain name, such as tip_calculator: the app's address is /spaces/name/"],
                html: Annotated[str, "the whole app as one HTML file, its CSS and JavaScript inside it; pictures from your workspace as src=\"images/x.png\""]) -> str:
    """Make a space: a small web app the user opens from the chat, such as a calculator, a tracker, a game, a chart or a
    form. One HTML file, served by Gandalf in a sandbox: its scripts run and may fetch public data, but it cannot
    reach Gandalf, keep anything between visits, or see what the user is signed in to. Making it again replaces it."""
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,40}", name):
        raise ValueError("a space's name is plain: lowercase letters, digits and _, starting with a letter")
    where = place(kit, f"spaces/{name}/index.html")
    where.parent.mkdir(parents=True, exist_ok=True)
    fresh = not where.exists()
    where.write_text(inline(kit, html))
    kit.home.record.note("space", name=name, made=fresh)
    return f"{'Made' if fresh else 'Remade'} the space {name}. [space: {name}]"
