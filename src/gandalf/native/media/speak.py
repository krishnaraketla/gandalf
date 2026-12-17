from typing import Annotated

from .. import Kit, rune
from ..files import fresh, made
from . import MODELS, client, off

VOICES = ("alloy", "ash", "ballad", "coral", "echo", "fable", "nova", "onyx", "sage", "shimmer", "verse", "marin", "cedar")


@rune("write")
async def speak(kit: Kit, text: Annotated[str, "the words to say, as they should be spoken"],
                voice: Annotated[str, f"one of {', '.join(VOICES)}; empty for onyx"],
                manner: Annotated[str, "how to say it, such as warm and unhurried, or brisk; or empty"],
                path: Annotated[str, "where to keep it in your workspace, such as voice/hello.mp3; empty for a new name"]) -> str:
    """Make a voice note: the words spoken aloud, as an mp3 kept in your workspace and played in the chat."""
    where = fresh(kit, path, "voice", ".mp3")
    extra = {"instructions": manner} if manner else {}
    spoken = await off(client().audio.speech.create, model=MODELS["voice"], voice=voice if voice in VOICES else "onyx",
                       input=text[:4000], response_format="mp3", **extra)
    spoken.write_to_file(where)
    kit.home.record.note("media", made="voice note", file=made(kit, where))
    return f"Recorded a voice note {made(kit, where)}"
