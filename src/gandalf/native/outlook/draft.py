from typing import Annotated

from .. import Kit, rune
from . import call, message


@rune("write")
async def draft(kit: Kit, to: Annotated[str, "the address, or addresses separated by commas"],
                subject: Annotated[str, "the subject line"], body: Annotated[str, "the message, as plain text"]) -> str:
    """Save an email as a draft in the user's Outlook. Nothing is sent."""
    await call(kit, "POST", "/me/messages", json=message(to, subject, body))
    return f"Draft saved in Outlook, to {to}. Nothing was sent."
