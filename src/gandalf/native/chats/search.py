from typing import Annotated

from .. import Kit, rune

SHOWN = 30  # the most places one search shows
NEAR = 60   # characters shown each side of the words


def near(text: str, low: str) -> str:
    at = text.lower().index(low)
    return " ".join(text[max(0, at - NEAR):at + len(low) + NEAR].split())


@rune("read")
async def search(kit: Kit, words: Annotated[str, "words to look for"],
                 chat: Annotated[str, "one chat's id, from chats.list, to search inside it; empty to search every chat"]) -> str:
    """Search your chats: every chat that says the words, one place each, newest first; or every place in one chat."""
    if not words.strip():
        raise ValueError("say the words to look for")
    if not chat:
        found = kit.home.chats.search(words)[:SHOWN]
        return "\n".join(f"{hit['id']}  {hit['at'][:10]}  {hit['title']}: {hit['said']}" for hit in found) or "Nothing in your chats matches."
    if not kit.home.chats.has(chat):
        raise ValueError(f"there is no chat {chat}; list them with chats.list")
    low = words.lower()
    places = [(index, message) for index, message in enumerate(kit.home.chats.messages(chat))
              if low in message.get("text", "").lower()]
    lines = [f"message {index} ({'You' if message['type'] == 'user' else 'Gandalf'}): {near(message['text'], low)}"
             for index, message in places[:SHOWN]]
    return "\n".join(lines) or "Nothing in that chat matches."
