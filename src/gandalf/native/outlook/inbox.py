from typing import Annotated

from .. import Kit, rune
from . import call, sender


@rune("read")
async def inbox(kit: Kit, count: Annotated[str, "how many of the newest messages to list, up to 25"]) -> str:
    """The newest messages in the Outlook inbox: each one's id, date, sender, subject and opening words."""
    limit = min(max(int(count or 10), 1), 25)
    reply = await call(kit, "GET", "/me/messages", params={
        "$top": limit, "$orderby": "receivedDateTime desc",
        "$select": "id,subject,from,receivedDateTime,bodyPreview"})
    found = reply.json().get("value", [])
    return "\n\n".join(f"{item['id']}\n{item.get('receivedDateTime', '')} · {sender(item)}\n"
                       f"{item.get('subject') or '(no subject)'}\n{item.get('bodyPreview', '')}" for item in found) or "The inbox is empty."
