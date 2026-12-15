"""The real thing: a hosted mind forges the fixture's runes from scratch. Run with `pytest -m live`."""

import pytest

from gandalf.engine.explorer import explore
from gandalf.engine.forge import forge
from gandalf.minds import summon
from gandalf.proving.prove import admit

WISHES = {
    "search_books": "Search by title or author and list the matching books with their page paths.",
    "open_book": "Open a book page and read its title, author and description.",
    "get_rating": "Read a book's average rating.",
    "add_to_shelf": "Put a book on one of the user's shelves.",
    "rate_book": "Give a book a rating from 1 to 5 stars.",
}

pytestmark = pytest.mark.live


async def test_a_mind_forges_runes_that_survive_the_proving_grounds(grimoire, session):
    forged = await forge(await explore(session), summon(), WISHES)
    assert {rune.name for rune in forged} == set(WISHES)
    verdicts = [await admit(grimoire, rune, session) for rune in forged]
    assert all(verdict.proven for verdict in verdicts), [verdict.failures for verdict in verdicts]
