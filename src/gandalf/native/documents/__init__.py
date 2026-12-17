"""documents: PDFs, slide decks, spreadsheets, and spaces (small web apps), made in the workspace. Each writes a
file, so each asks first; what is made shows in the chat, to open or download. A space is served by Gandalf's
own web app in a sandbox: its scripts run, but cannot reach Gandalf, the user's chats or anything signed in."""

import base64
import mimetypes
import re

from ..files import place

PICTURE = re.compile(r'(src=")([^":]+)(")')  # a picture named by a workspace path, not an address


def inline(kit, html: str) -> str:
    """Pictures named by a workspace path are put inside the page, so it needs nothing beside it."""

    def put(found):
        try:
            where = place(kit, found[2])
        except ValueError:
            return found[0]
        if not where.is_file():
            return found[0]
        kind = mimetypes.guess_type(where.name)[0] or "application/octet-stream"
        return f'{found[1]}data:{kind};base64,{base64.b64encode(where.read_bytes()).decode()}{found[3]}'

    return PICTURE.sub(put, html)
