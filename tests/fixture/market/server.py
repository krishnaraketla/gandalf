"""Mirkwood Market: a React shop (built into dist/) and the little API behind it. Every order, listing and
sign-in it receives is kept, so a test can check what the browser really did."""

import asyncio
import time
from contextlib import contextmanager
from pathlib import Path

from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse, Response
from starlette.routing import Route

from ..serving import serving

DIST = Path(__file__).parent / "dist"
SHOPPER = {"email": "shopper@example.com", "password": "correct-horse", "name": "Frodo Baggins"}
CODE = "246810"  # the "text message" code; the site shows it in a notice, as a demo would


def build(base: str = "", slow: float = 1.2) -> Starlette:
    """slow: seconds the recommendations take, so a page has something that arrives late."""
    orders, listings, signins = [], [], []

    async def body(request) -> dict:
        try:
            said = await request.json()
        except ValueError:
            return {}
        return said if isinstance(said, dict) else {}

    async def signin(request):
        said = await body(request)
        ok = said.get("email", "").strip().lower() == SHOPPER["email"] and said.get("password") == SHOPPER["password"]
        signins.append({"email": said.get("email", ""), "ok": ok, "step": "password"})
        if not ok:
            return JSONResponse({"error": "That email and password don't match an account."}, 401)
        return JSONResponse({"step": "code", "hint": f"Demo text message: your code is {CODE}"})

    async def verify(request):
        said = await body(request)
        ok = said.get("code", "").strip() == CODE
        signins.append({"email": said.get("email", ""), "ok": ok, "step": "code"})
        if not ok:
            return JSONResponse({"error": "That code isn't right. Check the message and try again."}, 401)
        return JSONResponse({"name": SHOPPER["name"], "email": SHOPPER["email"]})

    async def order(request):
        said = await body(request)
        items, payment = said.get("items") or [], said.get("payment") or {}
        if not items:
            return JSONResponse({"error": "Your cart is empty."}, 400)
        if not str(payment.get("token", "")).startswith("tok_"):
            return JSONResponse({"error": "Add a card before placing the order."}, 400)
        if not said.get("shipping", {}).get("name"):
            return JSONResponse({"error": "Add a shipping address."}, 400)
        made = {**said, "id": f"MK-{1001 + len(orders)}", "placed": time.strftime("%Y-%m-%d %H:%M")}
        orders.append(made)
        return JSONResponse({"id": made["id"], "total": said.get("total")})

    def placed(request):
        return next((o for o in orders if o["id"] == request.path_params["id"]), None)

    async def one_order(request):
        found = placed(request)
        return JSONResponse(found) if found else JSONResponse({"error": "No such order."}, 404)

    async def invoice(request):
        found = placed(request)
        if not found:
            return Response("No such order.", 404)
        rows = ["item,option,quantity,price"] + [f'"{i["title"]}","{i.get("option", "")}",{i["quantity"]},{i["price"]:.2f}' for i in found["items"]]
        rows += [f'"Shipping","{found.get("delivery", "")}",1,{found.get("shippingCost", 0):.2f}', f'"Total","",,{found.get("total", 0):.2f}']
        return Response("\n".join(rows) + "\n", media_type="text/csv",
                        headers={"content-disposition": f'attachment; filename="invoice-{found["id"]}.csv"'})

    async def listing(request):
        said = await body(request)
        if not said.get("title") or not said.get("price"):
            return JSONResponse({"error": "A listing needs a title and a price."}, 400)
        made = {**said, "id": f"L-{501 + len(listings)}"}
        listings.append(made)
        return JSONResponse({"id": made["id"]})

    async def recommendations(request):
        await asyncio.sleep(slow)
        return JSONResponse({"ids": [3, 11, 19, 27, 35, 43]})

    async def kept(request):
        what = {"orders": orders, "listings": listings, "signins": signins}.get(request.path_params["what"])
        return JSONResponse(what) if what is not None else Response(status_code=404)

    async def app(request):
        """A built file if there is one; any other address is a page of the app, which routes it itself."""
        path = (DIST / request.path_params["path"]).resolve()
        if DIST.resolve() in path.parents and path.is_file():
            return FileResponse(path)
        if not (DIST / "index.html").exists():
            return Response("The market is not built: run npm install && npm run build in tests/fixture/market.", 500)
        return FileResponse(DIST / "index.html", headers={"cache-control": "no-cache"})

    return Starlette(routes=[
        Route("/api/signin", signin, methods=["POST"]),
        Route("/api/verify", verify, methods=["POST"]),
        Route("/api/orders", order, methods=["POST"]),
        Route("/api/orders/{id}", one_order),
        Route("/api/orders/{id}/invoice.csv", invoice),
        Route("/api/listings", listing, methods=["POST"]),
        Route("/api/recommendations", recommendations),
        Route("/__{what:str}", kept),
        Route("/{path:path}", app),
    ])


@contextmanager
def serve(port: int = 0, slow: float = 1.2):
    with serving(lambda base: build(base, slow), port) as url:
        yield url
