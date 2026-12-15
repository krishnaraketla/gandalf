"""A kept sign-in: the tokens in the Strong Box, and the hand that puts them on each request."""

import asyncio
import json
import time

import httpx2

KEPT = "sign_in"  # where a thread's tokens are kept in the Strong Box
CLIENT = ("client_id", "client_secret")


def keep(strongbox, app: str, known: dict, tokens: dict) -> dict:
    fresh = {name: tokens[name] for name in ("access_token", "refresh_token") if tokens.get(name)}
    kept = {**known, **fresh, "expires_at": time.time() + tokens.get("expires_in", 3600)}
    strongbox.put(app, KEPT, json.dumps(kept))
    return kept


class Signed(httpx2.Auth):
    """Puts the user's token on every request, renewing it first when it is about to lapse."""

    def __init__(self, strongbox, app: str):
        self.strongbox, self.app, self.renewing = strongbox, app, asyncio.Lock()

    async def async_auth_flow(self, request):
        async with self.renewing:
            kept = json.loads(self.strongbox.get(self.app, KEPT) or "{}")
            if kept.get("expires_at", 0) < time.time() + 60 and kept.get("refresh_token"):
                house = self.strongbox.house  # the client's secret is the house's, not this person's
                client = {name: value for name in CLIENT if (value := kept.get(name) or house.get(kept.get("client", ""), name))}
                reply = yield httpx2.Request("POST", kept["token_endpoint"], data={"grant_type": "refresh_token", "refresh_token": kept["refresh_token"], **client})
                await reply.aread()
                if reply.status_code == 200:
                    kept = keep(self.strongbox, self.app, kept, reply.json())
        request.headers["authorization"] = f"Bearer {kept.get('access_token', '')}"
        yield request


def told(reply) -> dict:
    try:
        return reply.json() if isinstance(reply.json(), dict) else {}
    except ValueError:
        return {}
