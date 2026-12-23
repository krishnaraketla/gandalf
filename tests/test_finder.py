import sys

from conftest import wire
import pytest

from gandalf.agent.gandalf import Gandalf
from gandalf.agent.threads import open_threads
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind
from gandalf.mithril import registry as registry_
from test_outside import ROOT
from test_registry import HOSTED, OUT_OF_REACH

MAILBOX = {"name": "com.example/mailbox", "description": "A made-up mailbox.", "packages": [{
    "registryType": "pypi", "identifier": "mailbox", "version": "1.0", "transport": {"type": "stdio"}}]}


@pytest.fixture
def registry(monkeypatch):
    """The Registry, holding three servers. The mailbox package 'runs' as the fixture, not from PyPI."""

    async def seek(word, most=20):
        return [server for server in (HOSTED, MAILBOX, OUT_OF_REACH[0]) if word in server["name"]]

    async def entry(found):
        if found != MAILBOX["name"]:
            raise ValueError(f"the MCP Registry has no server named {found}")
        return MAILBOX

    monkeypatch.setattr(registry_, "seek", seek)
    monkeypatch.setattr(registry_, "entry", entry)
    monkeypatch.setitem(registry_.RUNNERS, "pypi", [sys.executable, "-m", "tests.fixture.mailbox"])
    monkeypatch.setenv("PYTHONPATH", ROOT)


async def cast(thread, rune, **inputs):
    result = await thread.call_tool(rune, inputs)
    return " ".join(part.text for part in result.content)


async def test_seeking_is_a_rune_that_lists_what_can_be_reached(home, registry):
    async with open_threads(home, Doorkeeper(FixedGate(False))) as (threads, _, _):
        assert {tool.name for tool in (await threads["mithril"].list_tools()).tools} == {"seek", "connect", "cut"}
        found = await cast(threads["mithril"], "seek", word="example")
    assert found.splitlines() == [
        "third-party registry com.example/docs:  [hosted at https://docs.example.com/mcp]",
        "third-party registry com.example/mailbox: A made-up mailbox. [runs " + f"{sys.executable} -m tests.fixture.mailbox]",
    ]
    assert home.record.entries("seek")[0] == {**home.record.entries("seek")[0], "word": "example", "found": 2, "official": False}


async def test_the_starter_list_comes_first(home, registry):
    async with open_threads(home, Doorkeeper(FixedGate(False))) as (threads, _, _):
        assert (await cast(threads["mithril"], "seek", word="notion")).startswith("starter notion: Notion's own server")
        assert (await cast(threads["mithril"], "seek", word="gmail")).startswith("starter gmail: Google's own Gmail server.")


async def test_an_official_server_hides_third_party_ones(home, registry, monkeypatch):
    """The Registry has a third-party 'gmail' server too, but the maker's own starter is the only one offered."""
    third = {"name": "io.github.someone/gmail-mcp", "description": "A third-party gmail.", "remotes": [
        {"type": "streamable-http", "url": "https://third.example.com/mcp"}]}

    async def seek(word, most=20):
        return [third]

    monkeypatch.setattr(registry_, "seek", seek)
    async with open_threads(home, Doorkeeper(FixedGate(False))) as (threads, _, _):
        found = await cast(threads["mithril"], "seek", word="gmail")
    assert found.splitlines() and all(line.startswith("starter ") for line in found.splitlines())
    assert "third-party" not in found
    assert home.record.entries("seek")[-1]["official"] is True


async def test_connecting_from_the_chat_asks_twice_and_the_app_is_usable_at_once(home, registry):
    asked = Doorkeeper(FixedGate(True))
    async with open_threads(home, asked) as (threads, _, _):
        assert await cast(threads["mithril"], "connect", name="mail", found="com.example/mailbox") == "Done. mail is connected with 5 tools."
        assert "Book club on Thursday" in await cast(threads["mail"], "list_messages")
        assert [ask.splitlines()[0] for ask in asked.gate.asked] == ["Open a mithril thread to mail?", "Admit mail's 5 tools?"]
        assert await cast(threads["mithril"], "cut", name="mail") == "Done. mail is cut."
        assert "mail" not in threads and home.threads.all() == []


@pytest.mark.parametrize("inputs, why", [
    ({"name": "mail", "found": "com.example/nothing"}, "the MCP Registry has no server named com.example/nothing"),
    ({"name": "Bad Name", "found": "com.example/mailbox"}, "String should match pattern"),
    ({"name": "mithril", "found": "com.example/mailbox"}, "already the name of an app"),
    ({"found": "com.example/mailbox"}, "name"),
])
async def test_a_connect_that_makes_no_sense_fails_plainly(home, registry, inputs, why):
    async with open_threads(home, Doorkeeper(FixedGate(True))) as (threads, _, _):
        result = await threads["mithril"].call_tool("connect", inputs)
    assert result.is_error and why in result.content[0].text and home.threads.all() == []


async def test_a_name_with_capitals_is_lowercased_before_it_is_checked(home, registry):
    async with open_threads(home, Doorkeeper(FixedGate(True))) as (threads, _, _):
        assert "Done" in await cast(threads["mithril"], "connect", name="Mail", found="com.example/mailbox")
    assert [card.name for card in home.threads.all()] == ["mail"]


async def test_nothing_is_connected_or_cut_while_the_user_is_away(home, registry):
    door = Doorkeeper(FixedGate(True))
    async with open_threads(home, door) as (threads, _, _), door.turn(away=True):
        assert "the thread was not opened" in await cast(threads["mithril"], "connect", name="mail", found="com.example/mailbox")
    assert door.gate.asked == [] and home.threads.all() == []


async def test_gandalf_seeks_then_connects_then_uses_the_app_in_one_conversation(home, registry):
    door = Doorkeeper(FixedGate(True))
    mind = ScriptedMind(*map(wire, [
        {"cast": "mithril.seek", "inputs": {"word": "mailbox"}},
        {"say": "I found com.example/mailbox. Connect it?"},
        {"cast": "mithril.connect", "inputs": {"name": "mail", "found": "com.example/mailbox"}},
        {"cast": "mail.read_message", "inputs": {"id": 2}},
        {"say": "Connected. Dune is due Friday."},
    ]))
    async with open_threads(home, door) as (threads, _, _):
        gandalf = Gandalf(mind, threads, home, door)
        first = [event async for event in gandalf.hear("Can you connect to my mailbox?")]
        second = [event async for event in gandalf.hear("Yes. Then read message 2.")]
    assert "- mithril.seek(word)" in mind.asked[0] and "mail.read_message" not in mind.asked[0]
    assert "registry com.example/mailbox" in first[1]["text"]
    assert "- mail.read_message(id: integer)" in mind.asked[3]  # the new app's tools are on offer the very next move
    assert "Dune is due back on Friday." in second[3]["text"]
