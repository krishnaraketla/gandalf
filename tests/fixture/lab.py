"""The lab: one page with every kind of control the browser runes handle, and a count of the forms sent to it."""

from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, Response
from starlette.routing import Route

LAB = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Lab</title></head><body>
<h1>Lab</h1>
<p id="said">Nothing yet</p>
<form action="/posted" method="post">
  <label>Full name <input name="name"></label>
  <label>Password <input type="password" name="pw"></label>
  <label>Colour <select name="colour"><option value="r">Red</option><option value="g">Green</option><option disabled>Black</option></select></label>
  <label><input type="checkbox" name="news"> Send me news</label>
  <label><input type="radio" name="size" value="s"> Small</label>
  <label><input type="radio" name="size" value="l"> Large</label>
  <button>Order</button>
</form>
<button onclick="said.textContent = confirm('Delete everything?') ? 'deleted' : 'kept'">Delete everything</button>
<button type="button" onclick="said.textContent = confirm('Place order for $5?') ? 'paid' : 'unpaid'">Place order</button>
<button type="button" onclick="said.textContent = confirm('Place order for $5?') ? 'paid' : 'unpaid'">Continue</button>
<button onclick="said.textContent = 'named ' + prompt('Your name?')">Ask my name</button>
<button onclick="alert('Saved!')">Save</button>
<div onmouseenter="tip.hidden = false">Menu</div><p id="tip" hidden>Secret menu item</p>
<p ondblclick="said.textContent = 'doubled'">Double me</p>
<p oncontextmenu="event.preventDefault(); said.textContent = 'righted'">Right me</p>
<div draggable="true" ondragstart="event.dataTransfer.setData('text/plain', 'card')">Card</div>
<div ondragover="event.preventDefault()" ondrop="event.preventDefault(); said.textContent = 'dropped'">Done column</div>
<a href="/report.csv">Report</a>
<a href="/other" target="_blank">Elsewhere</a>
<iframe src="/frame" title="Payment"></iframe>
<p id="late" hidden>Ready now</p>
<script>setTimeout(() => late.hidden = false, 800)</script>
<div style="height: 3000px"></div>
<p>The very bottom</p>
</body></html>"""

FRAME = """<!doctype html><html><body><label>Card number <input name="card"></label>
<button onclick="this.textContent = 'Paid inside'">Pay inside</button></body></html>"""


def build(base: str = "") -> Starlette:
    posts = []

    async def lab(request):
        return HTMLResponse(LAB)

    async def frame(request):
        return HTMLResponse(FRAME)

    async def other(request):
        return HTMLResponse("<!doctype html><title>Other</title><h1>Another page</h1>")

    async def checkout(request):
        return HTMLResponse("<!doctype html><title>Checkout</title><form action='/posted' method='post'><button>Continue</button></form>")

    async def report(request):
        return Response("book,stars\nDune,5\n", media_type="text/csv", headers={"content-disposition": 'attachment; filename="report.csv"'})

    async def posted(request):
        if request.method == "POST":
            posts.append((await request.body()).decode())
        return HTMLResponse(f"<!doctype html><title>Thanks</title><p>Thanks. Orders received: {len(posts)}</p>")

    async def seen(request):
        return JSONResponse(posts)

    return Starlette(routes=[
        Route("/", lab), Route("/frame", frame), Route("/other", other), Route("/checkout", checkout), Route("/report.csv", report),
        Route("/posted", posted, methods=["GET", "POST"]), Route("/__posts", seen),
    ])
