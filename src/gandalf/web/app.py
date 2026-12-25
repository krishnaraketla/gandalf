"""The chat server. It only answers on localhost, and only to its own page. Each person has a seat
of their own, opened by the key in their personal link."""

import asyncio
import getpass
import json
import os
import pwd
import re
import secrets
import time
from contextlib import asynccontextmanager
from functools import partial
from pathlib import Path
from urllib.parse import urlsplit

from opentelemetry import trace
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import HTTPConnection
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Mount, Route, WebSocketRoute
from starlette.staticfiles import StaticFiles
from starlette.websockets import WebSocket

from .. import push, titles, watch
from ..agent.gandalf import Gandalf
from ..home import Home
from . import listing
from .seats import Seat, Seats

HERE = Path(__file__).parent
KINDS = ("approved", "chosen", "keyhole", "signin", "signing", "stop", "react")  # what a chat message can be, besides text
REACTIONS = ("👍", "❤️", "😂", "😮", "🙏", "🔥", "👎")  # what the user can put on one of Gandalf's answers


def display_name(name: str) -> str:
    """The name the page shows. A customer keeps theirs; the owner is named, never just 'You'."""
    if name:
        return name
    if named := os.environ.get("GANDALF_NAME", "").strip():
        return named
    try:
        if gecos := pwd.getpwuid(os.getuid()).pw_gecos.split(",")[0].strip():
            return gecos.split()[0]
    except (KeyError, AttributeError):
        pass
    return getpass.getuser().replace(".", " ").title() or "You"


class Fresh(StaticFiles):
    """The page's scripts change with Gandalf, so a browser checks for a newer copy every time."""

    def file_response(self, *args, **kwargs):
        response = super().file_response(*args, **kwargs)
        response.headers["cache-control"] = "no-cache"
        return response


def watched(app, seats: Seats):
    """One span per request, named by its route's template so a chat or an app is counted, never named.
    It is kept in the home of the seat that asked."""

    async def measured(scope, receive, send):
        if scope["type"] != "http" or scope["path"].startswith("/static/"):
            return await app(scope, receive, send)
        status = 500  # unless a response starts: an endpoint that raised is answered with 500

        async def sending(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        entered = seats.customers.enter(HTTPConnection(scope).cookies.get("gandalf_key", ""))
        token = watch.here.set(entered[1].root if entered else watch.here.get())
        try:
            with watch.span(scope["method"], trace.SpanKind.SERVER) as current:
                try:
                    await app(scope, receive, sending)
                finally:
                    route = getattr(scope.get("route"), "path", "(no route)")
                    current.update_name(f"{scope['method']} {route}")
                    current.set_attributes({"gandalf.web.route": route, "gandalf.web.status": status})
                if status >= 500:
                    watch.fail(current)
        finally:
            watch.here.reset(token)

    return measured


def build(house: Home, summon, titler=None) -> Starlette:
    seats = Seats(house, summon)
    title_of = titler or partial(titles.ask, summon)  # the model that names each new chat
    titling = set()  # the names still being made

    def own_page(request) -> bool:
        """Another site's page may not talk to Gandalf."""
        return urlsplit(request.headers.get("origin", "")).netloc == request.headers["host"]

    @asynccontextmanager
    async def lifespan(app):
        seats.open()
        hearing = asyncio.create_task(hear_told())
        try:
            yield
        finally:
            hearing.cancel()
            await seats.close()

    async def hear_told():
        """A fire the scheduler lit is written to the home; an open page is shown it."""
        while True:
            for seat in list(seats.taken.values()):
                await heard_told(seat)
            await asyncio.sleep(0.4)

    async def heard_told(seat):
        path = seat.home.root / "told.jsonl"
        if not path.exists():
            return
        data = path.read_bytes()
        if len(data) < seat.told_at:
            seat.told_at = 0
        chunk, seat.told_at = data[seat.told_at:], len(data)
        if not seat.gate.show:
            return
        for line in chunk.splitlines():
            if line:
                await seat.gate.show(json.loads(line))

    async def enter(request):
        """A personal link's key is traded here for a cookie the page's scripts cannot read."""
        reply = JSONResponse({"ok": own_page(request)})
        if own_page(request):
            reply.set_cookie("gandalf_key", str((await request.json()).get("key", "")), httponly=True, samesite="strict", max_age=30 * 86400)
        return reply

    async def page(request):
        name = "page.html" if await seats.of(request) else "door.html"
        return FileResponse(HERE / name, headers={"cache-control": "no-cache"})

    async def touch_icon(request):  # iOS asks for these at the root when a bookmark or home-screen shortcut is made
        return FileResponse(HERE / "static" / "apple-touch-icon.png", media_type="image/png", headers={"cache-control": "no-cache"})

    async def worker(request):
        return FileResponse(HERE / "static" / "sw.js", media_type="text/javascript", headers={"cache-control": "no-cache"})

    async def push_key(request):
        seat = await seats.of(request)
        if not seat:
            return JSONResponse({}, 403)
        return JSONResponse({"key": push.remember(seat.home.root, request.headers.get("host", ""))["public"]})

    async def push_keep(request):
        """The page asks to be pushed, or to stop. Only our page, and only a seated one."""
        typed, seat = await request.json(), await seats.of(request)
        if not own_page(request) or not seat:
            return JSONResponse({"ok": False}, 403)
        try:
            if typed.get("off"):
                push.unsubscribe(seat.home.root, str(typed.get("endpoint", "")))
            else:
                push.subscribe(seat.home.root, typed, request.headers.get("host", ""))
        except ValueError:
            return JSONResponse({"ok": False}, 400)
        return JSONResponse({"ok": True})

    async def chat(socket: WebSocket):
        if not own_page(socket) or not (seat := await seats.of(socket)):
            return await socket.close(1008)
        await socket.accept()
        home, gate, door = seat.home, seat.gate, seat.door
        watch.here.set(home.root)  # this chat's turns and titles are measured into its own home
        me = socket.send_json
        await gate.opened(me)
        mind, turn, heard = summon(), None, 0
        try:
            async for message in socket.iter_json():
                heard += 1
                with watch.span(f"ws {next((kind for kind in KINDS if kind in message), 'text')}"):
                    if "approved" in message:
                        gate.answer("approval", message["approved"] is True, by=me, card=str(message.get("card", "")))
                    elif "chosen" in message:
                        gate.answer("choice", message["chosen"], by=me, card=str(message.get("card", "")))
                    elif "keyhole" in message:
                        gate.answer("keyhole", None, by=me)  # the user closed the Keyhole without typing
                    elif "signin" in message:
                        gate.answer("signin", None, by=me)  # the user closed the sign-in card
                    elif "signing" in message:
                        gate.answer("signing", "edit" if message["signing"] == "edit" else None, by=me)
                    elif "react" in message:
                        react(home, message)
                    elif "stop" in message:
                        if turn and not turn.done():  # the user stopped the turn: nothing more is cast
                            turn.cancel()
                            await asyncio.wait([turn])
                            await me({"type": "stopped"})
                    elif not turn or turn.done():
                        turn = asyncio.create_task(relay(seat, mind, message, socket))
        finally:
            with watch.span("ws closed", **{"gandalf.web.messages": heard}):  # a disconnect, and how much was said first
                pass
            gate.answer(None, None, by=me)  # a closed chat approves nothing
            if gate.show == me:
                gate.show = None
                if browser := seat.sessions.get("browser"):  # nobody is left at the live view to hand it back
                    browser.held = False
            if turn:
                turn.cancel()

    def react(home: Home, message: dict) -> None:
        """The user's reaction to one of Gandalf's answers, kept in its chat for him to see next time. An empty
        emoji takes it back; only the latest one on an answer counts."""
        chat, of, emoji = str(message.get("chat", "")), str(message.get("to", "")), str(message["react"])
        if (emoji in REACTIONS or not emoji) and home.chats.has(chat) and any(
                event.get("id") == of and event["type"] == "say" for event in home.chats.read(chat)):
            home.chats.add(chat, {"type": "reacted", "of": of, "emoji": emoji})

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

        heard_at = time.monotonic()
        with watch.span("ws turn") as measured:
            try:
                if not chat:
                    chat = (made := chats.new())["id"]
                    await socket.send_json({"type": "chat", **made})
                    task = asyncio.create_task(retitle(chats, chat, said, socket))  # named while Gandalf works
                    titling.add(task)
                    task.add_done_callback(titling.discard)
                gandalf = Gandalf(mind, seat.threads, seat.home, seat.door, chats.read(chat), seal=chats.seal(chat))
                await tell({"type": "user", "text": said, "id": about})
                await tell({"type": "read", "of": about})  # Gandalf has taken the message in, even if it then fails
                words, spell = seat.home.spellbook.words_for(said)
                async with seat.door.turn(chat=chat):
                    seat.gate.show = socket.send_json  # the page that asked is the page that is asked
                    async for event in gandalf.hear(words, spell, about):
                        if event["type"] == "say" and not event.get("next_steps"):  # an answer has an id, for the user's reaction
                            event = {**event, "id": secrets.token_hex(4)}
                        if heard_at:  # the first thing Gandalf shows: the speed the user feels
                            measured.set_attribute("gandalf.web.first_event_ms", (time.monotonic() - heard_at) * 1000)
                            heard_at = None
                        await tell(event)
            except asyncio.CancelledError:  # stopped by the user, or the chat was closed: the chat says so when shown again
                if chats.has(chat):
                    chats.add(chat, {"type": "stopped"})
                raise
            except Exception as problem:  # a turn must never die silently
                watch.fail(measured)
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

    async def act(request):
        """The user's own hands on Gandalf's browser, from the live view. Nothing here asks, since the user is the
        one acting; while they hold it, Gandalf's browser runes wait. What they type is never written down."""
        seat = await seats.of(request)
        if not own_page(request) or not seat or request.path_params["app"] != "browser" or not (session := seat.sessions.get("browser")):
            return JSONResponse({"ok": False}, 403)
        doing, page = await request.json(), session.page
        kind, size = doing.get("do"), page.viewport_size or {"width": 1280, "height": 720}
        at = lambda: (float(doing.get("x", 0)) * size["width"], float(doing.get("y", 0)) * size["height"])  # the picture's share, 0 to 1
        if kind == "take":
            session.held = True
            seat.home.record.note("browser_taken", url=page.url)
        elif kind == "give":
            session.held = False
            seat.gate.answer("handover", True)  # a hand-over card waiting on this is answered
            seat.home.record.note("browser_given", url=page.url)
        elif not session.held:
            return JSONResponse({"ok": False, "why": "take the browser over first"}, 409)
        elif kind == "click":
            await page.mouse.click(*at())
        elif kind == "scroll":
            await page.mouse.move(*at())
            await page.mouse.wheel(0, max(-2000, min(2000, float(doing.get("dy", 0)))))
        elif kind == "type":
            await page.keyboard.type(str(doing.get("text", ""))[:2000])
        elif kind == "key" and re.fullmatch(r"((Control|Meta|Shift|Alt)\+)*(\w{1,12}|[^\w\s])", key := str(doing.get("key", ""))):
            await page.keyboard.press(key)
        elif kind == "goto" and urlsplit(url := str(doing.get("url", ""))).scheme in ("http", "https"):
            await page.goto(url)
        elif kind == "back":
            await page.go_back()
        else:
            return JSONResponse({"ok": False, "why": "not something the live view does"}, 400)
        return JSONResponse({"ok": True, "held": session.held, "url": page.url})

    async def me(request):
        seat = await seats.of(request)
        return JSONResponse({"name": display_name(seat.name)} if seat else {}, 200 if seat else 403)

    async def seen(request):
        seat = await seats.of(request)
        return JSONResponse(seat.home.record.entries()[-40:] if seat else [], 200 if seat else 403)

    return Starlette(
        lifespan=lifespan,
        middleware=[Middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", *filter(None, os.environ.get("GANDALF_HOSTS", "").split(","))]),  # names others may reach it by, e.g. a private network name
                    Middleware(watched, seats=seats)],
        routes=[
            Route("/", page),
            Route("/apple-touch-icon.png", touch_icon),
            Route("/apple-touch-icon-precomposed.png", touch_icon),
            Route("/sw.js", worker),
            Route("/push", push_key),
            Route("/push", push_keep, methods=["POST"]),
            Route("/enter", enter, methods=["POST"]),
            Route("/me", me),
            Route("/record", seen),
            *listing.routes(seats, own_page),
            Route("/view/{app}", view),
            Route("/view/{app}/act", act, methods=["POST"]),
            Route("/keyhole", keyhole, methods=["POST"]),
            Route("/signin", signin, methods=["POST"]),
            WebSocketRoute("/chat", chat),
            Mount("/static", Fresh(directory=HERE / "static")),
        ],
    )
