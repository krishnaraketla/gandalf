import json
import os
import sys
from pathlib import Path

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters
from mcp.types import ElicitResult

from conftest import runes, writes
from gandalf.mithril import thread_for

SHELVE = ("add_to_shelf", {"book": "/book/1", "shelf": "read"})


@pytest.fixture
def stocked(grimoire, app):
    """A Grimoire holding the app and its runes: all proven, except one still a candidate."""
    grimoire.add(app)
    for rune in runes("one").values():
        grimoire.save(rune.model_copy(update={"status": "candidate" if rune.name == "rate_book" else "proven"}))
    return grimoire


def answering(action):
    async def answer(context, params):
        answer.asked.append(params.message)
        return ElicitResult(action=action)

    answer.asked = []
    return answer


async def test_only_proven_runes_travel_the_thread(stocked, session):
    async with Client(thread_for(stocked, session)) as client:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}
    assert set(tools) == {"search_books", "open_book", "get_rating", "add_to_shelf"}
    assert tools["search_books"].input_schema["required"] == ["query"]
    assert "asks for approval" in tools["add_to_shelf"].description


async def test_a_client_casts_a_read_rune(stocked, session):
    async with Client(thread_for(stocked, session)) as client:
        result = await client.call_tool("search_books", {"query": "Dune"})
    assert json.loads(result.content[0].text) == [{"title": "Dune", "author": "Frank Herbert", "url": "/book/1"}]


async def test_a_failed_cast_comes_back_as_an_error(stocked, session):
    async with Client(thread_for(stocked, session)) as client:
        result = await client.call_tool("search_books", {"query": "no such book"})
    assert result.is_error and "check failed" in result.content[0].text


@pytest.mark.parametrize("mode", ["auto", "legacy"])  # the 2026-07-28 round-trip, and the older mid-call question
async def test_a_write_asks_the_client_and_happens_on_yes(stocked, session, site, mode):
    approve = answering("accept")
    async with Client(thread_for(stocked, session), elicitation_callback=approve, mode=mode) as client:
        result = await client.call_tool(*SHELVE)
    assert not result.is_error and writes(site) == ["shelf 1"]
    assert "add_to_shelf" in approve.asked[0] and "shelf: read" in approve.asked[0]


@pytest.mark.parametrize("mode", ["auto", "legacy"])
async def test_a_declined_write_never_happens(stocked, session, site, mode):
    async with Client(thread_for(stocked, session), elicitation_callback=answering("decline"), mode=mode) as client:
        result = await client.call_tool(*SHELVE)
    assert result.is_error and "did not approve" in result.content[0].text
    assert writes(site) == []


async def test_a_client_that_cannot_ask_its_user_cannot_approve(stocked, session, site):
    async with Client(thread_for(stocked, session), mode="legacy") as client:
        result = await client.call_tool(*SHELVE)
    assert result.is_error and writes(site) == []


async def test_a_yes_for_one_request_does_not_cover_another(stocked, session, site):
    yes = {"approval": ElicitResult(action="accept")}
    async with Client(thread_for(stocked, session)) as client:
        asked = await client.session.call_tool(*SHELVE, allow_input_required=True)
        other = ("add_to_shelf", {"book": "/book/2", "shelf": "read"})
        result = await client.session.call_tool(
            *other, input_responses=yes, request_state=asked.request_state, allow_input_required=True
        )
    assert result.is_error and writes(site) == []


async def test_the_thread_serves_a_plain_client_over_stdio(stocked, tmp_path):
    (tmp_path / "home").mkdir()
    stocked.root.rename(tmp_path / "home" / "grimoire")
    server = StdioServerParameters(
        command=str(Path(sys.executable).parent / "gandalf"),
        args=["serve", "bookshelf"],
        env={**os.environ, "GANDALF_HOME": str(tmp_path / "home")},
    )
    async with Client(server) as client:
        result = await client.call_tool("get_rating", {"book": "/book/1"})
    assert json.loads(result.content[0].text) == {"rating": "4.3"}
    assert '"rune": "get_rating"' in (tmp_path / "home" / "record.jsonl").read_text()
