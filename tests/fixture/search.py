"""A local search-results page shaped like a Google hit list. Used when a live Google query is not wanted."""

from urllib.parse import parse_qs

from starlette.applications import Starlette
from starlette.responses import HTMLResponse
from starlette.routing import Route

HITS = {
    "example domain": [
        ("Example Domain", "https://example.com", "This domain is for use in documentation examples."),
        ("Example.org", "https://example.org", "Another example site."),
    ],
}


def build(base: str = "") -> Starlette:
    async def home(request):
        q = (parse_qs(request.url.query).get("q") or [""])[0]
        rows = HITS.get(q.lower().strip(), [])
        items = "".join(
            f'<div class="g"><a href="{url}"><h3>{title}</h3></a><cite>{url}</cite><p>{blurb}</p></div>'
            for title, url, blurb in rows
        ) or "<p>No results</p>"
        return HTMLResponse(
            f"<!doctype html><html><head><title>Search — {q}</title></head>"
            f"<body><h1>Search results for {q}</h1>{items}</body></html>"
        )

    return Starlette(routes=[Route("/search", home)])
