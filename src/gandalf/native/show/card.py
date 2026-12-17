from typing import Annotated

from .. import Kit, rune
from ..files import place, shown as named
from . import link, shown


@rune("read")
async def card(kit: Kit, title: Annotated[str, "the card's heading"],
               text: Annotated[str, "what the card says, in Markdown: a few lines, a list, or a small table"],
               picture: Annotated[str, "a picture from your workspace to show on it, such as images/fox.png; or empty"],
               url: Annotated[str, "a web address the card opens, such as the place's or the product's page; or empty"]) -> str:
    """Show a card in the chat: a heading, a few lines, a picture and a link. For a result worth setting apart,
    such as a booking, a product, a person, a place or a summary."""
    if picture and not (where := place(kit, picture)).is_file():
        raise ValueError(f"there is no picture {picture} in the workspace")
    return await shown(kit, "card", title=title, text=text, picture=named(kit, where) if picture else "", url=link(url))
