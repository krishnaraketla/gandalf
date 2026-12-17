"""Signing in to a hosted MCP server with OAuth. The user signs in in their own browser; Gandalf
sees no password, and the tokens that come back go to the Strong Box and nowhere else."""

import asyncio
import base64
import hashlib
import re
import secrets
from urllib.parse import urlencode, urlsplit

import httpx2
from mcp.shared._httpx_utils import create_mcp_http_client

from ..errors import ThreadDown
from . import callback
from .callback import GaveUp
from .outside import SAFE_URL, Thread, brief
from .signed import CLIENT, keep, told

OWN = {"client_id": f"Client ID of an OAuth client you made for it (allow it the redirect URI {callback.REDIRECT})",
       "client_secret": "That client's secret"}
RENEWABLE = {"accounts.google.com": {"access_type": "offline", "prompt": "consent"}}  # how Google is asked for a token that renews


async def desk_of(card: Thread) -> dict | None:
    """Where the server's users sign in: its authorization server's details, with the address and
    scopes the server names for itself. None when it asks for no sign-in."""
    site = urlsplit(card.url)
    known = f"{site.scheme}://{site.netloc}/.well-known/oauth-protected-resource"
    async with create_mcp_http_client() as web:
        for address in (known + site.path, known) if card.url else ():
            server = await read(web, address)
            for issuer in server.get("authorization_servers", [])[:1]:
                at = urlsplit(issuer)
                for where in (f"{at.scheme}://{at.netloc}/.well-known/oauth-authorization-server{at.path.rstrip('/')}",
                              f"{issuer.rstrip('/')}/.well-known/openid-configuration",
                              f"{site.scheme}://{site.netloc}/.well-known/oauth-authorization-server"):  # some publish it beside the server
                    if (desk := await read(web, where)).get("token_endpoint"):
                        return {**desk, "resource": server.get("resource", card.url), "scopes": server.get("scopes_supported", [])}
    return None


async def sign_in(card: Thread, desk: dict, strongbox, usher) -> None:
    """Walks the user through the desk until it works or they give up. After a failed try the usher
    shows what went wrong and asks again, so a mistyped detail can be put right.
    The client Gandalf signs in as belongs to the house, not to the person: the owner types it
    once, and after that everyone only signs in. The tokens are the person's own."""
    ends = [desk.get("authorization_endpoint", ""), desk["token_endpoint"]]
    if not all(re.fullmatch(SAFE_URL, end) for end in ends) or not card.url.startswith(desk["resource"].rstrip("/")):
        raise ThreadDown(f"{card.name}'s sign-in details do not add up")
    house, at = strongbox.house, urlsplit(ends[0]).netloc
    known = {name: kept for name in CLIENT if (kept := house.get(at, name))}
    wanted, problem = ({} if known or desk.get("registration_endpoint") else OWN), ""
    if wanted and not getattr(strongbox, "may_install", house is strongbox):
        raise GaveUp(f"this Gandalf has no client for {at} yet; whoever runs it sets that up first")
    while (typed := await usher.details(card.name, wanted, problem)) is not None:
        try:
            client, tokens = await attempt(card, desk, ends, typed or known, usher)
            for name, value in client.items():
                house.put(at, name, value)
            keep(strongbox, card.name, {"token_endpoint": ends[1], "client": at, "client_id": client["client_id"]}, tokens)
            return await usher.signed(card.name)
        except GaveUp:
            raise
        except ThreadDown as failed:
            problem = str(failed)
    raise GaveUp(f"nobody signed in to {card.name}")


async def attempt(card: Thread, desk: dict, ends: list[str], given: dict, usher) -> tuple[dict, dict]:
    """One try: the user's browser goes to the desk and comes back with a code, which is traded
    for tokens. Returns the client Gandalf signed in as, and the tokens."""
    verifier, state = secrets.token_urlsafe(48), secrets.token_urlsafe(24)
    extra = {"resource": desk["resource"]} if desk.get("resource_param", True) else {}  # Microsoft's v2 endpoints refuse it
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    async with create_mcp_http_client() as web:
        client = {name: value.strip() for name, value in given.items() if value.strip()} if given else await registered(card, desk, web)
        if not client.get("client_id"):
            raise ThreadDown("A client ID is needed.")
        query = {"response_type": "code", "client_id": client["client_id"], "redirect_uri": callback.REDIRECT, "state": state,
                 "code_challenge": challenge, "code_challenge_method": "S256", **extra,
                 "scope": " ".join(card.scopes or desk["scopes"]), **RENEWABLE.get(urlsplit(ends[0]).netloc, {})}
        url = f"{ends[0]}?{urlencode({name: value for name, value in query.items() if value})}"
        code = await came_back(lambda: usher.sent(card.name, url), state)
        reply = await web.post(ends[1], data={"grant_type": "authorization_code", "code": code, "redirect_uri": callback.REDIRECT,
                                              "code_verifier": verifier, **extra, **client})
    tokens = told(reply)
    if reply.status_code != 200 or "access_token" not in tokens:
        raise ThreadDown(f"You signed in, but {urlsplit(ends[1]).netloc} would not hand over a token "
                         f"({reply.status_code} {brief(tokens.get('error'))}). Check the client secret.")
    return client, tokens


async def registered(card: Thread, desk: dict, web) -> dict:
    """A client the desk registers for Gandalf on the spot. Where it registers nobody (Google), the
    user makes one themself and types its details instead."""
    reply = await web.post(desk["registration_endpoint"], json={
        "client_name": "Gandalf", "redirect_uris": [callback.REDIRECT], "grant_types": ["authorization_code", "refresh_token"],
        "response_types": ["code"], "token_endpoint_auth_method": "none"})
    if reply.status_code not in (200, 201):
        raise ThreadDown(f"{card.name} would not register Gandalf as a client ({reply.status_code}).")
    return {name: told(reply)[name] for name in OWN if told(reply).get(name)}


async def came_back(send, state: str, wait: float = 300) -> str:
    """Sends the user off, and returns the code their browser brings back to this machine."""
    async with callback.listening(state) as back:
        leaving = asyncio.ensure_future(send())
        try:
            done, _ = await asyncio.wait({back, leaving}, timeout=wait, return_when=asyncio.FIRST_COMPLETED)
        finally:
            leaving.cancel()
    if back in done and "code" in back.result():
        return back.result()["code"]
    if back in done:
        raise ThreadDown(f"The sign-in was turned down: {brief(back.result().get('error')) or 'no reason given'}.")
    if leaving in done and leaving.result() != "edit":
        raise GaveUp("the sign-in was cancelled")
    raise ThreadDown("Change the details and try again." if leaving in done else "Nobody finished signing in within five minutes.")


async def read(web, address: str) -> dict:
    try:
        reply = await web.get(address)
    except httpx2.HTTPError:
        return {}
    return told(reply) if reply.status_code == 200 else {}
