from typing import Annotated

from ...agent.unattended import report
from .. import Kit, rune


@rune("read")
async def notify(kit: Kit, text: Annotated[str, "what to tell the user, in a sentence or two"]) -> str:
    """Tell the user something now, even from work they are not watching, such as a Signal Fire's spell.
    It shows in their chat, or waits there until they next open it."""
    await report(kit.home, getattr(kit.door.gate, "tell", None) and kit.door.gate,
                 {"type": "fire", "name": "notice", "text": text, "chat": kit.door.chat or ""})
    kit.home.record.note("notified", text=text)
    return "The user has been told."
