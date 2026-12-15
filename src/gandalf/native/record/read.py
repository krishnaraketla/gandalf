import json
from typing import Annotated

from .. import Kit, rune

FAILED = ("failed", "BROKEN", "Not done", "thread_down")
MOST = 40


@rune("read")
async def read(kit: Kit, only: Annotated[str, "all, or failed for only what went wrong"],
               about: Annotated[str, "words an entry must hold, such as a rune or fire name; or empty"]) -> str:
    """Read the Seeing-stone Record, newest first: what you did, what you were asked, what failed.
    It does not record what anything cost."""
    entries = [json.dumps(entry, ensure_ascii=False) for entry in kit.home.record.entries()]
    picked = [line for line in reversed(entries)
              if (only != "failed" or any(word in line for word in FAILED)) and (not about or about.lower() in line.lower())]
    return "\n".join(line[:400] for line in picked[:MOST]) or "Nothing in the Record matches."
