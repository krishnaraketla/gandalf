"""The mailbox behind an OAuth sign-in, the way hosted MCP servers are: it says where its users
sign in, and turns away every call that carries no token from there.

python -m tests.fixture.mailbox.desk [port] [own]   (own: registers nobody, so you bring the client below)"""

import base64
import hashlib
import secrets
import sys
import threading
from urllib.parse import parse_qsl, urlencode

from starlette.applications import Starlette
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import Mount, Route

from ..serving import serving
from .server import build as mailbox

CLIENT = {"client_id": "mailbox-client", "client_secret": "mailbox-client-secret"}  # made up, for this fixture only


def build(base: str, registers: bool = True, life: int = 3600) -> Starlette:
    """life: how many seconds a token lasts before it must be renewed."""
    box = mailbox().streamable_http_app()
    clients, codes, tokens, renewals = {CLIENT["client_id"]: CLIENT["client_secret"]}, {}, set(), set()

    async def about_me(request):
        return JSONResponse({"resource": f"{base}/mcp", "authorization_servers": [base], "scopes_supported": ["mail.read", "mail.send"]})

    async def about_desk(request):
        registering = {"registration_endpoint": f"{base}/register"} if registers else {}
        return JSONResponse({"issuer": base, "authorization_endpoint": f"{base}/authorize", "token_endpoint": f"{base}/token", **registering})

    async def register(request):
        clients[name := f"client-{len(clients)}"] = ""
        return JSONResponse({"client_id": name}, 201)

    async def authorize(request):
        """A real desk shows a sign-in page here. This one says yes at once to any client it knows."""
        ask = request.query_params
        if ask.get("client_id") not in clients:
            return PlainTextResponse("Error 401: invalid_client. The OAuth client was not found.", 401)
        codes[code := secrets.token_hex(8)] = (ask["client_id"], ask["code_challenge"])
        return RedirectResponse(f"{ask['redirect_uri']}?{urlencode({'code': code, 'state': ask['state']})}")

    async def token(request):
        form = dict(parse_qsl((await request.body()).decode()))
        if clients.get(form.get("client_id")) != form.get("client_secret", ""):
            return JSONResponse({"error": "invalid_client"}, 401)
        proof = base64.urlsafe_b64encode(hashlib.sha256(form.get("code_verifier", "").encode()).digest()).rstrip(b"=").decode()
        if form["grant_type"] == "authorization_code" and codes.pop(form.get("code"), None) != (form["client_id"], proof):
            return JSONResponse({"error": "invalid_grant"}, 400)
        if form["grant_type"] == "refresh_token" and form.get("refresh_token") not in renewals:
            return JSONResponse({"error": "invalid_grant"}, 400)
        tokens.add(access := secrets.token_hex(8))
        renewals.add(renewal := secrets.token_hex(8))
        site.state.issued += 1
        return JSONResponse({"access_token": access, "refresh_token": renewal, "expires_in": life, "token_type": "Bearer"})

    async def guarded(scope, receive, send):
        bearer = dict(scope.get("headers", [])).get(b"authorization", b"").decode().removeprefix("Bearer ")
        if scope["type"] == "http" and bearer not in tokens:
            return await JSONResponse({"error": "invalid_token"}, 401)(scope, receive, send)
        await box(scope, receive, send)

    site = Starlette(lifespan=lambda app: box.router.lifespan_context(box), routes=[
        Route("/.well-known/oauth-protected-resource/mcp", about_me),
        Route("/.well-known/oauth-authorization-server", about_desk),
        Route("/register", register, methods=["POST"]),
        Route("/authorize", authorize),
        Route("/token", token, methods=["POST"]),
        Mount("/", guarded),
    ])
    site.state.issued = 0
    return site


if __name__ == "__main__":
    with serving(lambda base: build(base, registers="own" not in sys.argv), int(sys.argv[1]) if sys.argv[1:] else 8766) as address:
        print(f"{address}/mcp", flush=True)
        threading.Event().wait()
