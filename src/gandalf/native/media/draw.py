import base64
from typing import Annotated

from .. import Kit, rune
from ..files import fresh, made
from . import MODELS, client, off

SIZES = {"square": "1024x1024", "wide": "1536x1024", "tall": "1024x1536"}


@rune("write")
async def draw(kit: Kit, prompt: Annotated[str, "what the picture shows, in detail: subject, style, light, mood"],
               shape: Annotated[str, "square, wide or tall; empty for square"],
               path: Annotated[str, "where to keep it in your workspace, such as images/fox.png; empty for a new name"]) -> str:
    """Draw a new picture with an image model. It is kept in your workspace and shown in the chat."""
    where = fresh(kit, path, "images", ".png")
    reply = await off(client().images.generate, model=MODELS["image"], prompt=prompt, size=SIZES.get(shape or "square", SIZES["square"]), n=1)
    where.write_bytes(base64.b64decode(reply.data[0].b64_json))
    kit.home.record.note("media", made="picture", file=made(kit, where))
    return f"Drew {made(kit, where)}"
