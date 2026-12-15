from typing import Annotated

from .. import Kit, rune

DEFAULT = 30  # the chats a listing shows when no number is given
MOST = 50     # the most a listing shows


@rune("read")
async def list(kit: Kit, since: Annotated[str, "only chats changed on or after this day, as YYYY-MM-DD; empty for all"],
               limit: Annotated[str, "how many chats to show, newest first: 30 if empty, 50 at most"]) -> str:
    """List your chats, newest first: each one's id, the day it last changed, how many messages it holds and its title.
    Read one with chats.read, or search them with chats.search."""
    chats = kit.home.chats
    shown = [chat for chat in chats.all() if not since or chat["at"][:10] >= since][:min(int(limit or DEFAULT), MOST)]
    return "\n".join(f"{chat['id']}  {chat['at'][:10]}  {len(chats.messages(chat['id']))} messages  {chat['title']}"
                     for chat in shown) or "No chats match."
