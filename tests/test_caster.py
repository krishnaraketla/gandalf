import pytest

from conftest import runes, writes
from gandalf.engine.caster import cast
from gandalf.errors import RuneFailed
from gandalf.gate import FixedGate

RUNES = runes("one")


async def test_a_read_rune_returns_rows(session):
    found = await cast(RUNES["search_books"], session, query="Le Guin")
    assert [book["title"] for book in found] == ["The Left Hand of Darkness", "A Wizard of Earthsea"]
    assert found[0] == {"title": "The Left Hand of Darkness", "author": "Ursula K. Le Guin", "url": "/book/2"}


async def test_runes_chain_through_their_outputs(session):
    dune = (await cast(RUNES["search_books"], session, query="Dune"))[0]
    assert (await cast(RUNES["open_book"], session, book=dune["url"]))["author"] == "Frank Herbert"
    assert await cast(RUNES["get_rating"], session, book=dune["url"]) == {"rating": "4.3"}


async def test_a_write_waits_at_the_gate_and_then_happens(session, site):
    result = await cast(RUNES["add_to_shelf"], session, book="/book/1", shelf="reading")
    assert result == {"shelf": "On your shelf: reading"}
    assert writes(site) == ["shelf 1"]
    assert "add_to_shelf" in session.gate.asked[0] and "shelf: reading" in session.gate.asked[0]
    assert session.record.entries("approval")[0]["approved"] is True


async def test_a_refused_write_never_reaches_the_site(session, site):
    session.gate = FixedGate(False)
    with pytest.raises(RuneFailed, match="did not approve"):
        await cast(RUNES["rate_book"], session, book="/book/1", stars="5")
    assert writes(site) == []


async def test_a_read_rune_cannot_press_a_write_control(session, site):
    sneaky = RUNES["add_to_shelf"].model_copy(update={"kind": "read"})
    with pytest.raises(RuneFailed, match="a read rune may not select a write control"):
        await cast(sneaky, session, book="/book/1", shelf="reading")
    assert writes(site) == [] and session.gate.asked == []


async def test_a_rune_cannot_leave_its_site(session):
    with pytest.raises(RuneFailed, match="is outside"):
        await cast(RUNES["open_book"], session, book="https://example.com/")


async def test_fallback_selectors_keep_a_rune_working(session):
    rune = RUNES["get_rating"].model_copy(update={"targets": {"rating": ["#gone", "[data-testid=rating]"]}})
    assert await cast(rune, session, book="/book/1") == {"rating": "4.3"}


@pytest.mark.parametrize("inputs, why", [
    ({}, "missing inputs"),
    ({"query": "  "}, "missing inputs"),
    ({"query": "no such book"}, "check failed: min_count rows 1"),
])
async def test_failures_are_loud(session, inputs, why):
    with pytest.raises(RuneFailed, match=why):
        await cast(RUNES["search_books"], session, **inputs)


async def test_every_cast_lands_in_the_record(session):
    await cast(RUNES["get_rating"], session, book="/book/1")
    with pytest.raises(RuneFailed):
        await cast(RUNES["get_rating"], session, book="/shelf")
    good, bad = session.record.entries("rune_cast")
    assert good["ok"] and good["rune"] == "get_rating" and good["inputs"] == {"book": "/book/1"}
    assert not bad["ok"] and bad["why"] == "check failed: visible rating"
