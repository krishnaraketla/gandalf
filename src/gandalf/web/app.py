"""The chat server. It only answers on localhost, and only to its own page. Each person has a seat
of their own, opened by the key in their personal link."""

import asyncio
import secrets
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.staticfiles import StaticFiles
from starlette.websockets import WebSocket

from .. import titles
from ..agent.gandalf import Gandalf
from ..home import Home
from . import listing
from .seats import Seat, Seats

HERE = Path(__file__).parent


class Fresh(StaticFiles):
    """The page's scripts change with Gandalf, so a browser checks for a newer copy every time."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["cache-control"] = "no-cache"
        return response


def build(house: Home, summon, tick: float = 30, titler=None) -> Starlette:
    seats = Seats(house, summon, tick)
    title_of = titler or partial(titles.ask, summon)  # the model that names each new chat
    titling = set()  # the names still being made

    def own_page(request) -> bool:
        """Another site's page may not talk to Gandalf."""
        return urlsplit(request.headers.get("origin", "")).netloc == request.headers["host"]

    @asynccontextmanager
    async def lifespan(app):
        seats.open()
        try:
            yield
        finally:
            await seats.close()

    async def enter(request):
        """A personal link's key is traded here for a cookie the page's scripts cannot read."""
        reply = JSONResponse({"ok": own_page(request)})
        if own_page(request):
            reply.set_cookie("gandalf_key", str((await request.json()).get("key", "")), httponly=True, samesite="strict", max_age=30 * 86400)
        return reply

    async def page(request):
        name = "page.html" if await seats.of(request) else "door.html"
        return FileResponse(HERE / name, headers={"cache-control": "no-cache"})

    async def chat(socket: WebSocket):
        if not own_page(socket) or not (seat := await seats.of(socket)):
            return await socket.close(1008)
        await socket.accept()
        home, gate, door = seat.home, seat.gate, seat.door
        me = socket.send_json
        await gate.opened(me)
        mind, turn = summon(), None
        try:
            async for message in socket.iter_json():
                if "approved" in message:
                    gate.answer("approval", message["approved"] is True, by=me)
                elif "chosen" in message:
                    gate.answer("choice", message["chosen"], by=me)
                elif "keyhole" in message:
                    gate.answer("keyhole", None, by=me)  # the user closed the Keyhole without typing
                elif "signin" in message:
                    gate.answer("signin", None, by=me)  # the user closed the sign-in card
                elif "signing" in message:
                    gate.answer("signing", "edit" if message["signing"] == "edit" else None, by=me)
                elif "stop" in message:
                    if turn and not turn.done():  # the user stopped the turn: nothing more is cast
                        turn.cancel()
                        await asyncio.wait([turn])
                        await me({"type": "stopped"})
                elif not turn or turn.done():
                    turn = asyncio.create_task(relay(seat, mind, message, socket))
        finally:
            gate.answer(None, None, by=me)  # a closed chat approves nothing
            if gate.show == me:
                gate.show = None
            if turn:
                turn.cancel()

    async def retitle(chats, chat: str, said: str, socket: WebSocket) -> None:
        """A model names a new chat from its first message, and the page is told the name. If no name is made,
        the chat stays New chat: that is not a failed turn."""
        try:
            if name := await title_of(said):
                chats.rename(chat, name)
                await socket.send_json({"type": "retitled", "chat": chat, "title": name})
        except Exception:
            pass

    async def relay(seat: Seat, mind, message: dict, socket: WebSocket) -> None:
        """Send the browser everything that happens in one turn, including a failure, and keep it in
        the chat it was said in. A message with no chat starts one, and the page is told its id."""
        chats, said, chat = seat.home.chats, str(message["text"]), message.get("chat")
        about = secrets.token_hex(4)  # this message's id, for its receipt and any reaction

        async def tell(event: dict) -> None:
            chats.add(chat, event)
            await socket.send_json(event)

        try:
            if not chat:
                chat = (made := chats.new())["id"]
                await socket.send_json({"type": "chat", **made})
                task = asyncio.create_task(retitle(chats, chat, said, socket))  # named while Gandalf works
                titling.add(task)
                task.add_done_callback(titling.discard)
            gandalf = Gandalf(mind, seat.threads, seat.home, seat.door, chats.read(chat))
            await tell({"type": "user", "text": said, "id": about})
            await tell({"type": "read", "of": about})  # Gandalf has taken the message in, even if it then fails
            words, spell = seat.home.spellbook.words_for(said)
            async with seat.door.turn(chat=chat):
                seat.gate.show = socket.send_json  # the page that asked is the page that is asked
                async for event in gandalf.hear(words, spell, about):
                    await tell(event)
        except asyncio.CancelledError:  # stopped by the user, or the chat was closed: the chat says so when shown again
            if chats.has(chat):
                chats.add(chat, {"type": "stopped"})
            raise
        except Exception as problem:  # a turn must never die silently
            failed = {"type": "error", "text": f"{type(problem).__name__}: {problem}"}
            await (tell(failed) if chats.has(chat) else socket.send_json(failed))

    async def keyhole(request):
        """The secret comes here straight from the Keyhole card, not through the chat or the mind."""
        typed, seat = await request.json(), await seats.of(request)
        if not own_page(request) or not seat or [typed.get("app"), typed.get("name")] != seat.gate.wanted:
            return JSONResponse({"ok": False}, 403)
        seat.gate.answer("keyhole", str(typed.get("secret", "")))
        return JSONResponse({"ok": True})

    async def signin(request):
        """Sign-in details come here straight from the card, like a secret at the Keyhole."""
        typed, seat = await request.json(), await seats.of(request)
        if not own_page(request) or not seat or seat.gate.kind != "signin" or typed.get("app") != seat.gate.wanted[0]:
            return JSONResponse({"ok": False}, 403)
        seat.gate.answer("signin", {name: str(typed.get("values", {}).get(name, "")) for name in seat.gate.wanted[1:]})
        return JSONResponse({"ok": True})

    async def view(request):
        """What the browser Gandalf is driving looks like right now."""
        seat = await seats.of(request)
        if not seat or not (session := seat.sessions.get(request.path_params["app"])):
            return Response(status_code=404)
        return Response(await session.page.screenshot(type="jpeg", quality=55), media_type="image/jpeg",
                        headers={"cache-control": "no-store"})

    async def me(request):
        seat = await seats.of(request)
        return JSONResponse({"name": seat.name} if seat else {}, 200 if seat else 403)

    async def seen(request):
        seat = await seats.of(request)
        return JSONResponse(seat.home.record.entries()[-40:] if seat else [], 200 if seat else 403)

    return Starlette(
        lifespan=lifespan,
        middleware=[Middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])],
        routes=[
            Route("/", page),
            Route("/enter", enter, methods=["POST"]),
            Route("/me", me),
            Route("/record", seen),
            *listing.routes(seats, own_page),
            Route("/view/{app}", view),
            Route("/keyhole", keyhole, methods=["POST"]),
            Route("/signin", signin, methods=["POST"]),
            WebSocketRoute("/chat", chat),
            Mount("/static", Fresh(directory=HERE / "static")),
        ],
    )
