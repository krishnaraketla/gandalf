import pytest

from conftest import script
from gandalf.engine.atlas import Atlas
from gandalf.engine.explorer import explore
from gandalf.engine.forge import forge
from gandalf.minds.scripted import ScriptedMind

EMPTY = Atlas(app="bookshelf", base_url="http://books.test")
WISHES = {"search_books": "find books", "add_to_shelf": "shelve a book"}


async def test_only_wished_runes_are_forged_and_they_start_as_candidates():
    forged = await forge(EMPTY, ScriptedMind(script("one")), WISHES)
    assert [rune.name for rune in forged] == ["search_books", "add_to_shelf"]
    assert {rune.status for rune in forged} == {"candidate"} and {rune.app for rune in forged} == {"bookshelf"}


async def test_a_rejected_answer_is_sent_back_once():
    mind = ScriptedMind('{"runes": [{"name": "search_books", "kind": "read"}]}', script("one"))
    assert len(await forge(EMPTY, mind, WISHES)) == 2
    assert "Your last answer was rejected" in mind.asked[1] and "description" in mind.asked[1]


async def test_a_second_bad_answer_is_an_error():
    with pytest.raises(ValueError):
        await forge(EMPTY, ScriptedMind("nonsense: [", '{"runes": "still nonsense"}'), WISHES)


async def test_the_mind_is_shown_the_atlas(session):
    mind = ScriptedMind(script("one"))
    await forge(await explore(session), mind, WISHES)
    asked = mind.asked[0]
    assert "- search_books: find books" in asked
    assert "## Screen /book/:id" in asked
    assert "- write: button 'Add to shelf' in a post form" in asked
    assert "- input: input 'Search books' in a get form" in asked
    assert 'span[data-testid="rating"]' in asked
