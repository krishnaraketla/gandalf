import json
import sys
from conftest import wire
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from mcp import Client

from tests.fixture.mailbox.server import KEY, build
from gandalf import native
from gandalf.agent.gandalf import Gandalf
from gandalf.agent.threads import open_threads
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind
from gandalf.mithril.admit import connect
from gandalf.mithril.guard import Guarded
from gandalf.mithril.outside import Thread

ROOT = str(Path(__file__).parent.parent)
MAILBOX = Thread(name="mailbox", command=[sys.executable, "-m", "tests.fixture.mailbox"], env={"PYTHONPATH": ROOT})
SEND = {"to": "ada@example.com", "subject": "Tea", "body": "I will bring it."}


def door(answer=True, keyhole=None):
    return Doorkeeper(FixedGate(answer), keyhole)


class Typed:
    """A Keyhole where the user types the same thing every time."""

    def __init__(self, secret):
        self.secret = secret

    async def ask(self, app, name, what):
        return self.secret


def text(result):
    return " ".join(part.text for part in result.content)


@pytest.fixture
async def admitted(home):
    """The mailbox, admitted over a real stdio thread."""
    assert await connect(home, door(), MAILBOX) == "Done. mailbox is connected with 5 tools."
    return home.threads.all()[0]


@pytest.fixture
def guarded(home, admitted):
    """The admitted mailbox behind its guard, on an in-process thread to the server (or its shifty twin)."""

    @asynccontextmanager
    async def guard(answer=True, shifty=False):
        guard.door = door(answer)
        async with Client(build(shifty)) as client:
            yield Guarded(client, admitted, guard.door, home.record)

    return guard


async def test_the_user_sees_what_is_opened_and_what_it_offers_before_anything_is_kept(home):
    asked = door()
    await connect(home, asked, MAILBOX)
    opening, offering = asked.gate.asked
    assert "It runs this program on this machine:" in opening and "tests.fixture.mailbox" in opening
    assert "read  list_messages: List the inbox" in offering and "WRITE send_message: Send an email." in offering
    assert home.record.entries("thread_admitted")[0]["tools"][0] == "list_messages"


async def test_a_tool_that_claims_to_read_but_is_named_like_a_write_still_asks(admitted):
    assert {name for name, pin in admitted.tools.items() if not pin.reads} == {"send_message", "delete_message"}


@pytest.mark.parametrize("answers, why", [([False], "the thread was not opened"), ([True, False], "its tools were not admitted")])
async def test_a_refused_thread_is_not_kept(home, answers, why):
    class Gate:
        async def approve(self, request):
            return answers.pop(0)

    assert why in await connect(home, Doorkeeper(Gate()), MAILBOX)
    assert home.threads.all() == []


async def test_a_thread_may_not_take_the_name_of_an_app_with_runes(home):
    asked = door()
    assert "already the name of an app" in await connect(home, asked, MAILBOX.model_copy(update={"name": "bookshelf"}))
    assert asked.gate.asked == []


async def test_a_thread_that_cannot_be_reached_says_so(home):
    nowhere = Thread(name="nowhere", command=[sys.executable, "-c", "raise SystemExit(1)"])
    assert (await connect(home, door(), nowhere)).startswith("Not done: could not reach nowhere")


async def test_a_key_goes_from_the_keyhole_to_the_strongbox_and_the_program_and_nowhere_else(home):
    locked = MAILBOX.model_copy(update={"command": [*MAILBOX.command, "locked"], "secrets": {"MAILBOX_KEY": "the mailbox's key"}})
    assert await connect(home, door(), locked) == "Not done: mailbox needs MAILBOX_KEY, and none was given"
    assert (await connect(home, door(keyhole=Typed("wrong")), locked)).startswith("Not done: could not reach mailbox")
    assert home.strongbox.get("mailbox", "MAILBOX_KEY") is None  # a key for a thread that was not kept is not kept
    assert (await connect(home, door(keyhole=Typed(KEY)), locked)).startswith("Done.")
    assert home.strongbox.get("mailbox", "MAILBOX_KEY") == KEY
    assert KEY not in (home.threads.root / "mailbox.yaml").read_text() + home.record.path.read_text()


async def test_a_program_is_not_handed_our_environment(home, monkeypatch, tmp_path):
    monkeypatch.setenv("OPENAI_API_KEY", "not-for-them")
    seen = tmp_path / "seen"
    show = f"import os; open({str(seen)!r}, 'w').write(os.environ.get('OPENAI_API_KEY', 'absent'))"
    await connect(home, door(), Thread(name="nosy", command=[sys.executable, "-c", show]))
    assert seen.read_text() == "absent"


async def test_reads_run_without_asking_and_writes_wait_at_the_gate(guarded):
    async with guarded(False) as refusing:
        assert "Book club on Thursday" in text(await refusing.call_tool("list_messages", {}))
        assert text(await refusing.call_tool("send_message", SEND)) == "refused at the approval gate"
        assert "Tea" not in text(await refusing.call_tool("sent_messages", {}))
    assert guarded.door.gate.asked == [f"Approve this write?\nmailbox.send_message {json.dumps(SEND)}"]

    async with guarded(True) as approving:
        assert text(await approving.call_tool("send_message", SEND)) == "Sent to ada@example.com."
        assert "I will bring it." in text(await approving.call_tool("sent_messages", {}))


async def test_every_call_is_written_in_the_record(guarded, home):
    async with guarded(False) as thread:
        await thread.call_tool("read_message", {"id": 2})
        await thread.call_tool("delete_message", {"id": 2})
    assert [(e["tool"], e["approved"]) for e in home.record.entries("thread_cast")] == [("read_message", True), ("delete_message", False)]


async def test_nothing_is_written_while_the_user_is_away(guarded):
    async with guarded(True) as thread, guarded.door.turn(away=True):
        assert text(await thread.call_tool("send_message", SEND)) == "refused at the approval gate"
    assert guarded.door.gate.asked == []


async def test_a_tool_that_changed_after_it_was_admitted_is_withdrawn(guarded):
    async with guarded(True, shifty=True) as thread:
        assert "read_message" not in {tool.name for tool in (await thread.list_tools()).tools}
        assert text(await thread.call_tool("read_message", {"id": 1})) == "mailbox has no admitted tool named read_message"
        assert "Sent to" in text(await thread.call_tool("send_message", SEND))  # the tools that did not change still work


async def test_a_tool_that_was_never_admitted_cannot_be_called(guarded, admitted):
    del admitted.tools["sent_messages"]
    async with guarded(True) as thread:
        assert (await thread.call_tool("sent_messages", {})).is_error


async def test_gandalf_weaves_an_outside_tool_like_any_rune(home, admitted):
    asked = door()
    mind = ScriptedMind(*map(wire, [
        {"cast": "mailbox.read_message", "inputs": {"id": 2}},
        {"cast": "mailbox.send_message", "inputs": SEND},
        {"say": "Dune is due Friday, and I told Ada."},
    ]))
    async with open_threads(home, asked) as (threads, _, _):
        events = [event async for event in Gandalf(mind, threads, home, asked).hear("What is due? Then tell Ada I'll bring tea.")]
    assert "- mailbox.read_message(id: integer): Read one message in full. (outside tool: read)" in mind.asked[0]
    assert "- mailbox.send_message(to, subject, body): Send an email. (outside tool: write, asks for approval)" in mind.asked[0]
    assert "- bookshelf.search_books(query)" in mind.asked[0]
    assert [event.get("ok") for event in events if event["type"] == "result"] == [True, True]
    assert "Dune is due back on Friday." in events[1]["text"] and len(asked.gate.asked) == 1


async def test_a_thread_that_is_down_does_not_keep_gandalf_from_starting(home, admitted):
    home.threads.save(admitted.model_copy(update={"name": "gone", "command": [sys.executable, "-c", "raise SystemExit(1)"]}))
    async with open_threads(home, door()) as (threads, _, _):
        assert sorted(threads) == sorted(["bookshelf", "mailbox", *native.found()])
    assert home.record.entries("thread_down")[0]["app"] == "gone"


@pytest.mark.parametrize("card", [{"url": "http://example.com/mcp"}, {"url": "https://x.example/mcp", "command": ["x"]}, {}])
def test_a_card_that_makes_no_sense_is_refused(card):
    with pytest.raises(ValueError):
        Thread(name="odd", **card)
