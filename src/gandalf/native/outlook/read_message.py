from typing import Annotated
from urllib.parse import quote

from .. import Kit, rune
from . import call, sender


@rune("read")
async def read_message(kit: Kit, message: Annotated[str, "the id of a message, from the inbox"]) -> str:
    """Read one Outlook message in full, as plain text."""
    reply = await call(kit, "GET", f"/me/messages/{quote(message, safe='')}",
                       params={"$select": "subject,from,toRecipients,receivedDateTime,body"},
                       headers={"Prefer": 'outlook.body-content-type="text"'})
    item = reply.json()
    to = ", ".join(((entry.get("emailAddress") or {}).get("address", "")) for entry in item.get("toRecipients", []))
    return (f"From: {sender(item)}\nTo: {to}\nDate: {item.get('receivedDateTime', '')}\n"
            f"Subject: {item.get('subject') or '(no subject)'}\n\n{(item.get('body') or {}).get('content', '')}")
