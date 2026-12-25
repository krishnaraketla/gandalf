
from conftest import wire
import pytest

from gandalf.agent.gandalf import Gandalf
from gandalf.agent.keeping import keep
from gandalf.agent.threads import open_threads
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind
from gandalf.spellbook import Fire, Spell

SAVE = {"save_spell": "dune_rating", "words": "Tell me how Dune is rated."}
LIGHT = {"light_fire": "mornings", "when": "07:30", "spell": "dune_rating"}


def door(answer=True):
    return Doorkeeper(FixedGate(answer))


async def test_a_spell_is_saved_only_on_the_users_yes(home):
    refused, approved = door(False), door(True)
    assert await keep(SAVE, home, refused) == "Not done: the user did not approve it."
    assert home.spellbook.spells() == {}
    assert await keep(SAVE, home, approved) == "Done. /dune_rating: Tell me how Dune is rated."
    assert home.spellbook.spells()["dune_rating"].words == "Tell me how Dune is rated."
    assert approved.gate.asked == ["Save this spell?\n  /dune_rating: Tell me how Dune is rated."]
    assert [entry["approved"] for entry in home.record.entries("spellbook")] == [False, True]


async def test_a_fire_is_lit_and_put_out_from_the_chat(home):
    asked = door()
    assert await keep(LIGHT, home, asked) == "Not done: there is no spell named dune_rating; save it first"
    await keep(SAVE, home, asked)
    assert await keep(LIGHT, home, asked) == "Done. mornings: casts /dune_rating, 07:30"
    assert asked.gate.asked == ["Save this spell?\n  /dune_rating: Tell me how Dune is rated."]  # lighting needs no second yes
    assert home.spellbook.fires() == [Fire(name="mornings", when="07:30", spell="dune_rating")]
    assert await keep({"put_out": "mornings"}, home, asked) == "Done. mornings"
    assert home.spellbook.fires() == []


@pytest.mark.parametrize("move, why", [
    ({"save_spell": "../../etc/passwd", "words": "x"}, "String should match pattern"),   # a name is a file name
    ({"save_spell": "empty", "words": ""}, "at least 1 character"),
    ({"light_fire": "odd", "when": "soon", "health": "bookshelf"}, "when must look like"),
    ({"light_fire": "lost", "when": "every 1h", "health": "bank"}, "there is no app named bank"),
    ({"put_out": "nothing"}, "there is no Signal Fire named nothing"),
    ({"light_fire": "late", "when": "2020-01-01 17:00", "remind": "Buy flowers"}, "has already passed"),
])
async def test_a_change_that_makes_no_sense_is_refused_without_asking(home, move, why):
    asked = door()
    assert why in await keep(move, home, asked)
    assert asked.gate.asked == [] and not list(home.spellbook.root.rglob("*.yaml"))


async def test_a_spell_running_unattended_cannot_change_the_spellbook(home):
    away = door()
    home.spellbook.save(Spell(name="dune_rating", words="Tell me how Dune is rated."))
    async with away.turn(away=True):
        assert await keep(SAVE, home, away) == "Not done: the user did not approve it."
        assert await keep(LIGHT, home, away) == "Not done: nobody is here to light it."
    assert away.gate.asked == [] and home.spellbook.spells() == {"dune_rating": Spell(name="dune_rating", words="Tell me how Dune is rated.")}
    assert home.spellbook.fires() == []


def cast(rune, **inputs):
    return wire({"cast": rune, "inputs": inputs})


async def test_gandalf_sees_the_spellbook_and_changes_it_through_runes(home):
    home.spellbook.save(Spell(name="old_one", words="Find books by Le Guin."))
    save = cast("grimoire.save_spell", **{"name": "dune_rating", "words": "Tell me how Dune is rated."})
    light = cast("fires.light", name="mornings", when="07:30", spell="dune_rating")
    mind = ScriptedMind(save, light, wire({"say": "Saved and lit."}))
    async with open_threads(home, asked := door()) as (threads, _, _):
        events = [event async for event in Gandalf(mind, threads, home, asked).hear("Save that and run it each morning")]
    assert [event["type"] for event in events] == ["cast", "result", "cast", "result", "say"]
    assert "- /old_one: Find books by Le Guin." in mind.asked[0] and "Signal Fires:\n(none)" in mind.asked[0]
    assert "Done. /dune_rating: Tell me how Dune is rated." in mind.asked[1]
    assert "- mornings: 07:30, casts /dune_rating" in mind.asked[2]


async def test_a_reminder_is_set_from_the_chat_and_gandalf_knows_the_time(home):
    remind = cast("fires.light", name="flowers", when="2099-12-15 17:00", spell="", remind="Buy flowers", health="")
    mind = ScriptedMind(remind, wire({"say": "I will remind you at 17:00."}))
    async with open_threads(home, asked := door()) as (threads, _, _):
        async with asked.turn(chat="0123456789ab"):  # as the web app does, for the chat it was said in
            [event async for event in Gandalf(mind, threads, home, asked).hear("Remind me to buy flowers after work")]
    assert "\nNow: " in mind.asked[0]
    assert asked.gate.asked == []  # the reminder is lit from the request itself
    assert home.spellbook.fires() == [Fire(name="flowers", when="2099-12-15 17:00", remind="Buy flowers", chat="0123456789ab")]
