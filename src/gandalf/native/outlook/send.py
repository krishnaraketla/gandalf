from typing import Annotated

from .. import Kit, rune
from . import call, message


@rune("write")
async def send(kit: Kit, to: Annotated[str, "the address, or addresses separated by commas"],
               subject: Annotated[str, "the subject line"], body: Annotated[str, "the message, as plain text"]) -> str:
    """Send an email from the user's Outlook account now. Only ever after the user has approved this exact message."""
    await call(kit, "POST", "/me/sendMail", json={"message": message(to, subject, body), "saveToSentItems": True})
    return f"Sent from Outlook to {to}."
