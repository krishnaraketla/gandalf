"""What the page lists beside the chat: the person's chats, their Signal Fires and their mithril threads."""

import re
from datetime import datetime
from urllib.parse import urlsplit

from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Route

from .. import native
from ..mithril.admit import cut as cut_thread
from ..mithril.registry import STARTERS
from ..native.outlook import SUGGESTION as OUTLOOK
from ..signal_fire import lit, next_burn
from ..spellbook import Fire
from ..watch.context import filled
from . import calendar_file, feedback, horizon, library, uploads, watching

STARTER = {s["name"]: s for s in [*STARTERS, OUTLOOK]}


def logo_for(name: str, where: str) -> list[str]:
    """Where the app's own favicon may be, in the order to try: its starter's icon, then its site's /favicon.ico.
    A program has none, so it gets no address and the page shows the generic icon."""
    starter = STARTER.get(name, {})
    site = urlsplit(starter.get("site") or where)
    favicon = f"{site.scheme}://{site.netloc}/favicon.ico" if site.scheme in ("http", "https") else ""
    return [address for address in dict.fromkeys([starter.get("icon", ""), favicon]) if address]
SHOT = re.compile(r"\d{8}-\d{6}-\d{6}\.jpg")  # the names the browser gives its screenshots


def routes(seats, own_page) -> list[Route]:
    async def seated(request):
        seat = await seats.of(request)
        return seat.home if seat and (request.method == "GET" or own_page(request)) else None

    async def chats(request):
        home = await seated(request)
        return JSONResponse(home.chats.all() if home else [], 200 if home else 403)

    async def chat(request):
        home, chat = await seated(request), request.path_params["chat"]
        if not home or not home.chats.has(chat):
            return JSONResponse([], 404)
        kept = []
        for event in home.chats.read(chat):
            if event.get("type") == "say" and event.get("context"):
                event = {**event, "context": filled(event["context"])}
            kept.append(event)
        return JSONResponse(kept)

    async def seen(request):
        home, chat = await seated(request), request.path_params["chat"]
        if not home or not home.chats.has(chat):
            return JSONResponse({"ok": False}, 404)
        home.chats.seen(chat)
        return JSONResponse({"ok": True})

    async def rename(request):
        home, chat = await seated(request), request.path_params["chat"]
        if not home or not home.chats.has(chat):
            return JSONResponse({"ok": False}, 404)
        home.chats.rename(chat, str((await request.json()).get("title", "")))
        return JSONResponse({"ok": True})

    async def pin(request):
        home, chat = await seated(request), request.path_params["chat"]
        if not home or not home.chats.has(chat):
            return JSONResponse({"ok": False}, 404)
        home.chats.pin(chat, bool((await request.json()).get("on")))
        return JSONResponse({"ok": True})

    async def delete(request):
        """The page asks the user before it calls this, so the click is their yes."""
        home, chat = await seated(request), request.path_params["chat"]
        if not home or not home.chats.has(chat):
            return JSONResponse({"ok": False}, 404)
        home.chats.delete(chat)
        home.record.note("chat_deleted", chat=chat, by="chat list")
        return JSONResponse({"ok": True})

    async def search(request):
        """The words come in the request's body, so no server log keeps what was looked for."""
        home, words = await seated(request), str((await request.json()).get("words", "")).strip()
        return JSONResponse(home.chats.search(words) if home and len(words) > 1 else [], 200 if home else 403)

    async def shot(request):
        """A screenshot Gandalf's browser kept, for the step that took it. Only the names it makes are served."""
        home, name = await seated(request), request.path_params["name"]
        if not home or not SHOT.fullmatch(name) or not (path := home.root / "shots" / name).is_file():
            return Response(status_code=404)
        return FileResponse(path, headers={"cache-control": "no-store"})

    async def workspace(request):
        """A file Gandalf made in the workspace, to show or download from the chat. Nothing it holds can run here:
        it is served with a sandbox, its type as named, and no hidden files at all."""
        home, path = await seated(request), request.path_params["path"]
        root = home.workspace.resolve() if home else None
        where = (root / path).resolve() if root else None
        if not where or root not in where.parents or not where.is_file() or any(part.startswith(".") for part in where.relative_to(root).parts):
            return Response(status_code=404)
        return FileResponse(where, headers={"cache-control": "no-store", "x-content-type-options": "nosniff",
                                            "content-security-policy": "sandbox; default-src 'none'; img-src 'self' data:; media-src 'self'; style-src 'unsafe-inline'"},
                            filename=where.name, content_disposition_type="attachment" if "download" in request.query_params else "inline")

    async def spaces(request):
        """The spaces Gandalf has made: each folder under workspace/spaces that holds an index.html."""
        home = await seated(request)
        if not home:
            return JSONResponse([], 403)
        root = home.workspace / "spaces"
        names = []
        if root.is_dir():
            for path in sorted(root.iterdir()):
                if re.fullmatch(r"[a-z][a-z0-9_]{0,40}", path.name) and (path / "index.html").is_file():
                    names.append(path.name)
        return JSONResponse(names)

    async def space(request):
        """A space: a small web app Gandalf made. Its page runs in a sandbox of its own, with an origin of no site, so
        its scripts cannot reach Gandalf's page, chats, cards or anything signed in, and are sent no cookie."""
        home, name = await seated(request), request.path_params["name"]
        if not home or not re.fullmatch(r"[a-z][a-z0-9_]{0,40}", name) or not (where := home.workspace / "spaces" / name / "index.html").is_file():
            return Response(status_code=404)
        return FileResponse(where, media_type="text/html", headers={
            "cache-control": "no-store", "x-content-type-options": "nosniff", "referrer-policy": "no-referrer",
            "content-security-policy": "sandbox allow-scripts allow-forms allow-modals allow-popups allow-downloads"})

    async def fires(request):
        if not (home := await seated(request)):
            return JSONResponse([], 403)
        now, outs = datetime.now().astimezone(), home.record.entries("fire_out")
        return JSONResponse([{
            "name": fire.name, "when": fire.when, "once": fire.once, "does": fire.does(),
            "next": next_burn(fire, lit(home.record, fire.name), now).isoformat(timespec="minutes"),
            "last": next(({"at": out["at"], "outcome": out["outcome"]} for out in reversed(outs) if out["name"] == fire.name), None),
        } for fire in home.spellbook.fires()])

    async def put_out(request):
        """The page asks the user before it calls this, so the click is their yes."""
        home, name = await seated(request), request.path_params["name"]
        if not home or name not in {fire.name for fire in home.spellbook.fires()}:
            return JSONResponse({"ok": False}, 404)
        home.spellbook.forget(Fire, name)
        home.record.note("spellbook", asked=f"Put out this Signal Fire?\n  {name}", approved=True, by="fires page")
        return JSONResponse({"ok": True})

    async def threads(request):
        if not (home := await seated(request)):
            return JSONResponse({}, 403)
        since = {entry["app"]: entry["at"] for entry in home.record.entries("thread_admitted")}
        return JSONResponse({
            "apps": [{
                "name": card.name, "where": card.where, "logo": logo_for(card.name, card.where), "api": card.api, "program": bool(card.command),
                "sign_in": card.sign_in, "keys": len(card.secrets), "since": since.get(card.name),
                "tools": [{"name": name, "reads": pin.reads} for name, pin in card.tools.items()],
            } for card in home.threads.all()],
            "suggested": [{"name": s["name"], "about": s["about"], "logo": logo_for(s["name"], "")} for s in [*STARTERS, OUTLOOK]],  # always offered, connected or not
            "native": [{"name": name, "runes": sorted(runes)} for name, runes in sorted(native.found().items())],
        })

    async def cut(request):
        """The page asks the user before it calls this, so the click is their yes."""
        if not (home := await seated(request)) or not (cards := [c for c in home.threads.all() if c.name == request.path_params["name"]]):
            return JSONResponse({"ok": False}, 404)
        cut_thread(home, cards[0])
        seat = await seats.of(request)
        seat.drop(cards[0].name)  # and out of the open chats at once
        return JSONResponse({"ok": True})

    return [
        Route("/chats", chats),
        Route("/chats/{chat}", chat),
        Route("/chats/{chat}/title", rename, methods=["POST"]),
        Route("/chats/{chat}/seen", seen, methods=["POST"]),
            Route("/chats/{chat}/pin", pin, methods=["POST"]),
        Route("/chats/{chat}/delete", delete, methods=["POST"]),
        Route("/search", search, methods=["POST"]),
        Route("/shots/{name}", shot),
        Route("/workspace/{path:path}", workspace),
        Route("/spaces", spaces),
        Route("/spaces/{name}/", space),
        Route("/fires", fires),
        Route("/fires/{name}/out", put_out, methods=["POST"]),
        Route("/threads", threads),
        Route("/threads/{name}/cut", cut, methods=["POST"]),
        *library.routes(seated),
        *calendar_file.routes(seated),  # its paths before those that name an event
        *horizon.routes(seated),
        *uploads.routes(seated),
        *watching.routes(seated),
        *feedback.routes(seated),
    ]
