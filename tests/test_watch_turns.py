import json
import sqlite3

import pytest

from conftest import wire
from gandalf import watch
from gandalf.agent.gandalf import Gandalf
from gandalf.watch import store
from gandalf.agent.threads import open_threads
from gandalf.errors import MindFailed
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind

SEARCH = {"cast": "bookshelf.search_books", "inputs": {"query": "Dune"}}
SHELVE = {"cast": "bookshelf.add_to_shelf", "inputs": {"book": "/book/1", "shelf": "read"}}


@pytest.fixture(scope="module", autouse=True)
def watching(tmp_path_factory):
    watch.start(tmp_path_factory.mktemp("unhomed"))
    yield
    watch.stop()


def rows(home, query: str) -> list[dict]:
    db = sqlite3.connect(home.root / "telemetry.db")
    db.row_factory = sqlite3.Row
    return [dict(row) for row in db.execute(query)]


async def turn(home, *moves, approve=True) -> list[dict]:
    door = Doorkeeper(FixedGate(approve))
    async with open_threads(home, door) as (threads, _, _):
        gandalf = Gandalf(ScriptedMind(*map(wire, moves)), threads, home, door)
        return [event async for event in gandalf.hear("Shelve Dune")]


async def test_one_turn_is_one_trace_of_its_casts_and_approvals(home):
    events = await turn(home, SEARCH, SHELVE, SEARCH, {"say": "Shelved."})
    [kept] = rows(home, "select * from turns")
    assert (kept["outcome"], kept["moves"], kept["casts"], kept["repeats"], kept["ok"]) == ("answered", 4, 3, 1, 1)
    casts = rows(home, "select * from rune_casts order by started")
    assert [cast["rune"] for cast in casts] == ["bookshelf.search_books", "bookshelf.add_to_shelf", "bookshelf.search_books"]
    assert {cast["trace"] for cast in casts} == {kept["trace"]} and {cast["parent"] for cast in casts} == {kept["span"]}
    [asked] = rows(home, "select trace, attributes from spans where name = 'approval'")
    assert asked["trace"] == kept["trace"] and '"gandalf.approval.granted": true' in asked["attributes"]
    assert events[-1]["trace"] == kept["trace"]  # the answer carries its trace, for thumbs up or down
    assert home.record.entries("casting")[-1]["trace"] == kept["trace"]  # and so does the Record
    [span] = rows(home, "select attributes from spans where name = 'invoke_agent gandalf'")
    stamped = json.loads(span["attributes"])
    assert stamped["gandalf.harness"] == "grouped-runes-short-desc" and stamped["gandalf.turn.cap"] == 12
    assert stamped["gandalf.price_date"] and len(stamped["gandalf.prompt_hash"]) == 16


async def test_a_mind_that_gives_nothing_usable_marks_the_turn_failed(home):
    door = Doorkeeper(FixedGate(True))
    async with open_threads(home, door) as (threads, _, _):
        gandalf = Gandalf(ScriptedMind("{", "{"), threads, home, door)
        with pytest.raises(MindFailed):
            _ = [event async for event in gandalf.hear("Hello")]
    [kept] = rows(home, "select outcome from turns")
    assert kept["outcome"] == "failed"


async def test_a_rune_that_does_not_exist_is_kept_as_a_failed_cast(home):
    await turn(home, {"cast": "nowhere.nothing", "inputs": {}}, {"say": "No such rune."})
    [cast] = rows(home, "select * from rune_casts")
    assert (cast["rune"], cast["ok"]) == ("nowhere.nothing", 0)


async def test_no_rune_input_or_result_reaches_the_store(home):
    await turn(home, {"cast": "bookshelf.search_books", "inputs": {"query": "secret-words-xyz"}}, {"say": "Done."})
    kept = b"".join(path.read_bytes() for path in home.root.glob("telemetry.db*"))
    assert b"secret-words-xyz" not in kept and b"Dune" not in kept


async def test_keeping_content_writes_rune_inputs_and_results(home):
    store.drop_content = False
    try:
        await turn(home, {"cast": "bookshelf.search_books", "inputs": {"query": "secret-words-xyz"}}, {"say": "Done."})
        kept = b"".join(path.read_bytes() for path in home.root.glob("telemetry.db*"))
        assert b"secret-words-xyz" in kept
        [cast] = rows(home, "select attributes from spans where name = 'execute_tool bookshelf.search_books'")
        attributes = json.loads(cast["attributes"])
        assert "secret-words-xyz" in attributes["gandalf.content.inputs"]
        assert attributes["gandalf.content.result"]
        [turn_span] = rows(home, "select attributes from spans where name = 'invoke_agent gandalf'")
        stamped = json.loads(turn_span["attributes"])
        assert stamped["gandalf.content.request"] == "Shelve Dune"
        assert stamped["gandalf.content.answer"] == "Done."
    finally:
        store.drop_content = True
