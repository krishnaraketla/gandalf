from typing import Annotated

from .. import Kit, rune
from ..files import place
from . import MODELS, client, off

SHOWN = 20_000


@rune("read")
async def transcribe(kit: Kit, path: Annotated[str, "a voice note or other recording in your workspace: mp3, m4a, wav, webm or mp4"]) -> str:
    """Write down what is said in a recording."""
    source = place(kit, path)
    if not source.is_file():
        raise ValueError(f"there is no recording {path} in the workspace")
    with source.open("rb") as sound:
        heard = await off(client().audio.transcriptions.create, model=MODELS["hearing"], file=sound)
    return heard.text[:SHOWN] or "Nothing was said."
