"""Open the connection an outside thread's card describes. Secrets go from the Strong Box straight
into the connection; nothing else on this machine is handed over."""

from mcp import Client
from mcp.client.stdio import StdioServerParameters
from mcp.client.streamable_http import streamable_http_client
from mcp.shared._httpx_utils import create_mcp_http_client

from ..errors import ThreadDown
from . import openapi
from .outside import Thread
from .signed import KEPT, Signed


def reach(card: Thread, strongbox) -> Client:
    """An MCP client, not yet connected. A program gets a bare environment plus the card's own
    settings and secrets, so it never sees the model keys or anything else in ours."""
    secrets = {name: strongbox.get(card.name, name) for name in card.secrets}
    if missing := [name for name, secret in secrets.items() if not secret]:
        raise ThreadDown(f"{card.name} needs {', '.join(missing)}; store it with `gandalf keyhole {card.name} NAME`")
    if card.sign_in and not strongbox.get(card.name, KEPT):
        raise ThreadDown(f"{card.name} needs you to sign in again; connect it once more")
    if card.api:
        return Client(openapi.serve(card, secrets), read_timeout_seconds=60)
    if card.url:
        web = create_mcp_http_client(headers=secrets, auth=Signed(strongbox, card.name) if card.sign_in else None)
        return Client(streamable_http_client(card.url, http_client=web), read_timeout_seconds=60)
    program = StdioServerParameters(command=card.command[0], args=card.command[1:], env=card.env | secrets)
    return Client(program, read_timeout_seconds=60)
