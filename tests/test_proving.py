from conftest import runes, script, writes
from gandalf.engine.caster import cast
from gandalf.minds.scripted import ScriptedMind
from gandalf.proving.health import check_health
from gandalf.proving.prove import admit, prove
from gandalf.proving.repair import repair

RUNES = runes("one")
READS = ["get_rating", "open_book", "search_books"]


async def admit_all(grimoire, session):
    return [await admit(grimoire, rune, session) for rune in RUNES.values()]


def statuses(grimoire):
    return {rune.name: rune.status for rune in grimoire.runes("bookshelf")}


async def test_a_good_read_rune_is_proven_by_clean_runs_and_breakage(session):
    verdict = await prove(RUNES["search_books"], session)
    assert verdict.proven and verdict.clean_runs == 6 and verdict.failures == []
    assert session.record.entries("proved")[0]["rune"] == "search_books"


async def test_a_write_rune_is_proven_once_with_approval(session, site):
    verdict = await prove(RUNES["add_to_shelf"], session)
    assert verdict.proven and verdict.clean_runs == 1
    assert writes(site) == ["shelf 1"] and len(session.gate.asked) == 1


async def test_a_rune_with_a_wrong_selector_is_rejected(session):
    wrong = RUNES["get_rating"].model_copy(update={"targets": {"rating": ["#nowhere"]}})
    verdict = await prove(wrong, session)
    assert not verdict.proven and verdict.failures[0] == "get_rating: check failed: visible rating"


async def test_a_rune_without_trials_cannot_be_proven(session):
    verdict = await prove(RUNES["get_rating"].model_copy(update={"trials": []}), session)
    assert not verdict.proven and verdict.failures == ["no trials to prove it with"]


async def test_proven_runes_enter_the_grimoire(grimoire, session):
    assert all(verdict.proven for verdict in await admit_all(grimoire, session))
    assert set(statuses(grimoire).values()) == {"proven"}


async def test_health_check_flags_runes_a_redesign_broke(grimoire, session, redesigned):
    await admit_all(grimoire, session)
    session.app.base_url = redesigned
    verdicts = await check_health(grimoire, session)
    assert [verdict.rune for verdict in verdicts] == READS and not any(verdict.proven for verdict in verdicts)
    assert [name for name, status in statuses(grimoire).items() if status == "broken"] == READS


async def test_repair_reforges_and_reproves_broken_runes(grimoire, session, redesigned):
    await admit_all(grimoire, session)
    session.app.base_url = redesigned
    await check_health(grimoire, session)
    mind = ScriptedMind(script("two"))

    verdicts = await repair(grimoire, session, mind)

    assert [verdict.rune for verdict in verdicts] == ["search_books", "open_book", "get_rating"]
    assert all(verdict.proven for verdict in verdicts)
    assert set(statuses(grimoire).values()) == {"proven"}
    assert "failed in the Proving Grounds: get_rating: check failed: visible rating" in mind.asked[0]
    assert "table#hits" in mind.asked[0]
    mended = next(rune for rune in grimoire.runes("bookshelf") if rune.name == "search_books")
    assert (await cast(mended, session, query="Hobbit"))[0]["author"] == "J. R. R. Tolkien"


async def test_nothing_to_repair_asks_no_mind(grimoire, session):
    await admit_all(grimoire, session)
    assert await repair(grimoire, session, ScriptedMind()) == []
