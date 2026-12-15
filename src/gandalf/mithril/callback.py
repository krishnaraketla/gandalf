"""Where a browser comes back to after a sign-in. One listener on this machine serves every
sign-in under way, so two people can be signing in at once; each is known by the state it sent out."""

import asyncio
import hmac
from contextlib import asynccontextmanager
from urllib.parse import parse_qsl, urlsplit

from ..errors import ThreadDown

PORT = 8702
REDIRECT = f"http://127.0.0.1:{PORT}/callback"
waiting: dict[str, asyncio.Future] = {}
listener = None


class GaveUp(ThreadDown):
    """The user chose not to sign in, or nobody was there to."""


async def answer(reader, writer):
    asked = (await reader.readline()).decode(errors="replace").split(" ")
    query = dict(parse_qsl(urlsplit(asked[1]).query)) if len(asked) > 1 else {}
    back = next((back for state, back in waiting.items() if hmac.compare_digest(state, query.get("state", ""))), None)
    if back and not back.done():
        back.set_result(query)
    said = "Signed in. You can close this tab and go back to Gandalf." if back and "code" in query else "Nothing was signed in."
    writer.write(f"HTTP/1.1 200 OK\r\ncontent-type: text/plain\r\nconnection: close\r\n\r\n{said}".encode())
    await writer.drain()
    writer.close()


@asynccontextmanager
async def listening(state: str):
    """Yields what the browser will bring back for this state."""
    global listener
    waiting[state] = asyncio.get_running_loop().create_future()
    try:
        if len(waiting) == 1:
            listener = await asyncio.start_server(answer, "127.0.0.1", PORT)
        yield waiting[state]
    except OSError:
        raise GaveUp(f"port {PORT} on this machine is busy, so the browser has nowhere to come back to") from None
    finally:
        del waiting[state]
        if not waiting and listener:
            listener.close()
            listener = None
