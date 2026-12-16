"""The bookshelf site: search, book pages, a shelf, and a log of every write it receives."""

from urllib.parse import parse_qs

from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import Route

from . import door, layout_one, layout_two
from .account import READER
from .books import BOOKS, BY_ID


def build(layout: int = 1, locked: bool = False) -> Starlette:
    """A locked site takes no writes until the reader signs in."""
    view = {1: layout_one, 2: layout_two}[layout]
    shelves, ratings, writes, signed_in = {}, {}, [], [not locked]

    async def form_of(request):
        return {key: values[0] for key, values in parse_qs((await request.body()).decode()).items()}

    def found(request):
        return BY_ID[int(request.path_params["id"])]

    async def home(request):
        return HTMLResponse(view.home(BOOKS))

    async def search(request):
        query = request.query_params.get("q", "")
        hits = [b for b in BOOKS if query and query.lower() in f'{b["title"]} {b["author"]}'.lower()]
        return HTMLResponse(view.results(query, hits))

    async def book(request):
        b = found(request)
        return HTMLResponse(view.book(b, shelves.get(b["id"]), ratings.get(b["id"])))

    async def shelf(request):
        return HTMLResponse(view.shelf([(BY_ID[id], name) for id, name in shelves.items()]))

    async def write(request):
        b, action, form = found(request), request.path_params["action"], await form_of(request)
        if not signed_in[0]:
            return RedirectResponse("/sign-in", 303)
        writes.append(f'{action} {b["id"]}')
        if action == "shelf":
            shelves[b["id"]] = form["shelf"]
        if action == "rate":
            ratings[b["id"]] = int(form["stars"])
        return RedirectResponse(f'/book/{b["id"]}', 303)

    async def sign_out(request):
        writes.append("sign-out")
        signed_in[0] = not locked
        return HTMLResponse(view.home(BOOKS))

    async def sign_in(request):
        if request.method == "GET":
            return HTMLResponse(view.shell("Sign in", door.sign_in()))
        if await form_of(request) != READER:
            return HTMLResponse(view.shell("Sign in", door.sign_in("Wrong user name or password.")), 401)
        writes.append("sign-in")
        signed_in[0] = True
        return HTMLResponse(view.shell("Welcome", door.welcome(READER["username"])))

    async def seen_writes(request):
        return JSONResponse(writes)

    async def robots(request):
        return PlainTextResponse("User-agent: *\nDisallow: /search\nDisallow: /staff\n")

    async def guarded(request):  # what a bot wall looks like: an empty page and a challenge header
        return HTMLResponse("", 202, {"x-amzn-waf-action": "challenge"})

    return Starlette(routes=[
        Route("/", home),
        Route("/search", search),
        Route("/shelf", shelf),
        Route("/sign-out", sign_out),
        Route("/sign-in", sign_in, methods=["GET", "POST"]),
        Route("/book/{id:int}", book),
        Route("/book/{id:int}/{action}", write, methods=["POST"]),
        Route("/__writes", seen_writes),
        Route("/guarded", guarded),
        Route("/robots.txt", robots),
    ])
