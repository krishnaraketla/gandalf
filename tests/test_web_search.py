import httpx
import pytest

from gandalf.native.web import search as search_rune
from gandalf.native.web.search import search


class Kit:
    def __init__(self, home):
        self.home = home


async def test_search_asks_for_a_key_when_there_is_none(home):
    with pytest.raises(ValueError, match="tavily_key"):
        await search(Kit(home), words="the bell jar")


async def test_search_posts_the_query_with_the_key_and_lists_results(home, monkeypatch):
    home.strongbox.house.put("web", "tavily_key", "tvly-test")
    assert ("web", "tavily_key") not in home.strongbox.names()
    seen = {}

    def answer(request: httpx.Request) -> httpx.Response:
        seen.update(auth=request.headers["authorization"], body=request.read().decode())
        return httpx.Response(200, json={"results": [{"title": "The Bell Jar", "url": "https://example.com/bj", "content": "A novel."}]})

    real = httpx.AsyncClient
    monkeypatch.setattr(search_rune.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(answer), **kw))
    text = await search(Kit(home), words="the bell jar")
    assert seen["auth"] == "Bearer tvly-test" and '"query":"the bell jar"' in seen["body"]
    assert text == "The Bell Jar\nhttps://example.com/bj\nA novel."
