"""show: widgets in the chat, beside Gandalf's answer: a card, a map, and buttons the user can tap to reply.
Showing changes nothing, so nothing asks. Each is kept in the chat, so it is there when the chat is opened again."""

import re
from urllib.parse import urlsplit

from .. import tell

WHAT = {"card": "a card", "map": "a map", "options": "reply buttons"}


def link(url: str) -> str:
    if url and urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"{url} is not a web address")
    return url


def choices(options: str | list) -> list[str]:
    listed = options if isinstance(options, list) else re.split(r"\|" if "|" in options else ",", options)
    return [str(option).strip() for option in listed if str(option).strip()][:8]


async def shown(kit, kind: str, **details) -> str:
    await tell(kit, {"type": "shown", "kind": kind, **details})
    title = details.get("title")
    return f"Shown in the chat: {WHAT[kind]}{f' ({title})' if title else ''}."
