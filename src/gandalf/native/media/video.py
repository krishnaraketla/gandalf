from typing import Annotated

from .. import Kit, rune
from ..files import fresh, made
from . import MODELS, client, off

SIZES = {"wide": "1280x720", "tall": "720x1280"}


@rune("write")
async def video(kit: Kit, prompt: Annotated[str, "what happens in the clip: subject, action, setting, camera, light, sound"],
                seconds: Annotated[str, "4, 8 or 12; empty for 4"],
                shape: Annotated[str, "wide or tall; empty for wide"],
                path: Annotated[str, "where to keep it in your workspace, such as videos/waves.mp4; empty for a new name"]) -> str:
    """Make a short video clip with a video model. It takes a few minutes; the clip is kept in your workspace and
    shown in the chat. For long work, a companion can make it while you carry on."""
    length = seconds if seconds in ("4", "8", "12") else "4"
    where = fresh(kit, path, "videos", ".mp4")
    maker = client()
    clip = await off(maker.videos.create_and_poll, model=MODELS["video"], prompt=prompt, seconds=length, size=SIZES.get(shape or "wide", SIZES["wide"]))
    if clip.status != "completed":
        problem = getattr(getattr(clip, "error", None), "message", "") or clip.status
        raise ValueError(f"the video model did not finish: {problem}")
    (await off(maker.videos.download_content, clip.id, variant="video")).write_to_file(where)
    kit.home.record.note("media", made="video", file=made(kit, where), seconds=length)
    return f"Made a {length}-second clip {made(kit, where)}"
