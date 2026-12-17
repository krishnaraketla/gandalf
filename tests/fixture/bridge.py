"""Two pages with complementary facts. A multi-tab task must open both."""

from starlette.applications import Starlette
from starlette.responses import HTMLResponse
from starlette.routing import Route

ALPHA = """<!doctype html><html><head><title>Bridge Alpha</title></head>
<body><h1>Bridge Alpha</h1><p id="code">The door code is 24601.</p></body></html>"""

BETA = """<!doctype html><html><head><title>Bridge Beta</title></head>
<body><h1>Bridge Beta</h1><p id="name">The guest is named River.</p></body></html>"""


def build(base: str = "") -> Starlette:
    async def alpha(request):
        return HTMLResponse(ALPHA)

    async def beta(request):
        return HTMLResponse(BETA)

    return Starlette(routes=[Route("/alpha", alpha), Route("/beta", beta)])
