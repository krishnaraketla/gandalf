from typing import Annotated

from .. import Kit, rune

SHOWN = 40  # the most messages one reading shows
CUT = 400   # the most characters of one message


@rune("read")
async def read(kit: Kit, chat: Annotated[str, "the chat's id, from chats.list"],
               start: Annotated[str, "the message to start from, numbered from 0: 0 for the first, or where the last reading said to read on"],
               count: Annotated[str, "how many messages, 40 at most; empty for 40"]) -> str:
    """Read one chat, oldest first: the user's words and Gandalf's replies, a page at a time."""
    if not kit.home.chats.has(chat):
        raise ValueError(f"there is no chat {chat}; list them with chats.list")
    messages = kit.home.chats.messages(chat)
    first = max(0, int(start or 0))
    page = messages[first:first + min(int(count or SHOWN), SHOWN)]
    title = next((item["title"] for item in kit.home.chats.all() if item["id"] == chat), chat)
    last = first + len(page)
    head = (f'Chat "{title}" ({chat}), messages {first} to {last - 1} of {len(messages)}, numbered from 0.' if page
            else f'Chat "{title}" ({chat}) has {len(messages)} messages.')
    more = f" Read on with start={last}." if last < len(messages) else ""
    lines = [f"{'You' if message['type'] == 'user' else 'Gandalf'} ({message['at'][:16].replace('T', ' ')}): "
             f"{' '.join(message.get('text', '').split())[:CUT]}" for message in page]
    return "\n".join([head + more, *lines])
