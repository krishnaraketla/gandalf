import base64
from typing import Annotated

from .. import Kit, rune
from ..files import fresh, made, place
from . import MODELS, client, off


@rune("write")
async def edit_image(kit: Kit, path: Annotated[str, "the picture in your workspace to change"],
                     prompt: Annotated[str, "what to change, and what to keep as it is"],
                     to: Annotated[str, "where to keep the new picture; empty for a new name beside it (the original is kept)"]) -> str:
    """Change a picture with an image model: add, remove, restyle or extend. The original stays as it was."""
    source = place(kit, path)
    if not source.is_file():
        raise ValueError(f"there is no picture {path} in the workspace")
    where = fresh(kit, to or str(source.relative_to(kit.home.workspace.resolve()).with_name(f"{source.stem}-edited.png")), "images", ".png")
    with source.open("rb") as image:
        reply = await off(client().images.edit, model=MODELS["image"], image=image, prompt=prompt, n=1)
    where.write_bytes(base64.b64decode(reply.data[0].b64_json))
    kit.home.record.note("media", made="edited picture", file=made(kit, where))
    return f"Made {made(kit, where)} from {path}"
