from datetime import date, timedelta
import json

import pytest

from conftest import runes, wire, writes
from gandalf.agent.gandalf import Gandalf
from gandalf.agent.threads import open_threads
from gandalf.errors import MindFailed
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind

SEARCH = {"cast": "bookshelf.search_books", "inputs": {"query": "Dune"}}
SHELVE = {"cast": "bookshelf.add_to_shelf", "inputs": {"book": "/book/1", "shelf": "read"}}


@pytest.fixture
def summon(home):
    """Gandalf with a scripted mind, on real threads to the fixture site."""

    def gandalf(threads, *moves):
        mind = ScriptedMind(*(move if isinstance(move, str) else wire(move) for move in moves))
        return Gandalf(mind, threads, home, gandalf.door)

    def threads(approve=True):
        gandalf.door = Doorkeeper(FixedGate(approve))
        return open_threads(home, gandalf.door)

    gandalf.threads, gandalf.home = threads, home
    return gandalf


async def heard(gandalf, said):
    return [event async for event in gandalf.hear(said)]


async def test_gandalf_weaves_runes_into_an_answer(summon):
    async with summon.threads() as (threads, _, _):
        gandalf = summon(threads, SEARCH, {"cast": "bookshelf.get_rating", "inputs": {"book": "/book/1"}}, {"say": "Dune is rated 4.3."})
        events = await heard(gandalf, "How is Dune rated?")
    assert [event["type"] for event in events] == ["cast", "result", "cast", "result", "say"]
    assert json.loads(events[3]["text"]) == {"rating": "4.3"} and events[-1]["text"] == "Dune is rated 4.3."
    asked = gandalf.mind.asked
    assert "- bookshelf.search_books(query)" in asked[0] and "How is Dune rated?" in asked[0]
    assert '"url": "/book/1"' in asked[1]  # the mind sees each result before its next move
    casting = gandalf.home.record.entries("casting")[0]
    assert casting["wove"] == ["bookshelf.search_books", "bookshelf.get_rating"] and casting["request"] == "How is Dune rated?"
    assert casting["spell_name"] == ""


async def test_a_write_waits_for_the_users_yes(summon, site):
    async with summon.threads(approve=True) as (threads, _, _):
        events = await heard(summon(threads, SHELVE, {"say": "Done."}), "Mark Dune as read")
    assert events[1]["ok"] and writes(site) == ["shelf 1"]


async def test_a_refused_write_does_not_happen_and_gandalf_is_told(summon, site):
    async with summon.threads(approve=False) as (threads, _, _):
        gandalf = summon(threads, SHELVE, {"say": "Not done."})
        events = await heard(gandalf, "Mark Dune as read")
    assert not events[1]["ok"] and "did not approve" in events[1]["text"] and writes(site) == []
    assert "Failed: add_to_shelf: the user did not approve this write" in gandalf.mind.asked[1]


async def test_a_rune_that_does_not_exist_is_not_cast(summon):
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, {"cast": "bank.send_money", "inputs": {}}, {"say": "I cannot."}), "Pay Bob")
    assert events[1] == {"type": "result", "ok": False, "text": "there is no rune named bank.send_money"}


def remember(fact, scroll="user"):
    return {"cast": "chronicle.remember", "inputs": {"fact": fact, "scroll": scroll, "on": ""}}


async def test_gandalf_remembers_across_conversations(summon):
    async with summon.threads() as (threads, _, _):
        await heard(summon(threads, remember("Prefers paperbacks"), {"say": "Noted."}), "I prefer paperbacks")
        later = summon(threads, {"say": "Paperbacks."})
        await heard(later, "What do I prefer?")
    assert f"- {date.today()}: Prefers paperbacks" in later.mind.asked[0]  # not marked unconfirmed


async def test_facts_go_in_scrolls_and_every_scroll_is_read_user_first(summon, home):
    moves = [remember("Grows tomatoes", "garden"), remember("Work ends at 18:00"), remember("x", "../escape"), {"say": "Noted."}]
    async with summon.threads() as (threads, _, _):
        events = await heard(gandalf := summon(threads, *moves), "I grow tomatoes and finish work at six")
        later = summon(threads, {"say": "18:00."})
        await heard(later, "When does my work end?")
    assert [e["ok"] for e in events if e["type"] == "result"] == [True, True, False]
    assert "a scroll's name is a plain word" in gandalf.mind.asked[3]
    assert set(home.chronicle.scrolls()) == {"user", "today", "soon", "ahead", "garden"}  # the standard ones are always there
    seen = later.mind.asked[0]
    assert seen.index("Scroll user:") < seen.index("Work ends at 18:00") < seen.index("Scroll garden:") < seen.index("Grows tomatoes")


async def test_a_fact_remembered_after_outside_content_stays_unconfirmed_until_the_user_says_so(summon, home):
    read = {"cast": "bookshelf.search_books", "inputs": {"query": "Dune"}}
    confirm = {"cast": "chronicle.confirm", "inputs": {"scroll": "user", "words": "Dune"}}
    async with summon.threads() as (threads, _, _):
        await heard(summon(threads, read, remember("Loves Dune"), {"say": "Noted."}), "Find Dune")
        assert "(unconfirmed: came after outside content): Loves Dune" in home.chronicle.read()
        await heard(summon(threads, confirm, {"say": "Confirmed."}), "Yes, I love Dune")
    assert "unconfirmed" not in home.chronicle.read() and "Loves Dune" in home.chronicle.read()
    assert summon.door.gate.asked[-1].startswith("Approve this write?\nchronicle.confirm")


async def test_a_fact_remembered_later_in_a_chat_that_holds_outside_content_stays_unconfirmed(summon, home):
    read = {"cast": "bookshelf.search_books", "inputs": {"query": "Dune"}}
    async with summon.threads() as (threads, _, _):
        gandalf = summon(threads, read, {"say": "Found it."}, remember("Loves Dune"), {"say": "Noted."})
        for said in ("Find Dune", "I love Dune"):
            async with gandalf.door.turn():  # as the web app does: each message is a turn of its own
                await heard(gandalf, said)
    assert "(unconfirmed: came after outside content): Loves Dune" in home.chronicle.read()  # what was read is still in the chat


async def test_a_say_with_next_steps_does_not_end_the_turn(summon):
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, {"say": "Searching for Dune.", "next_steps": "Search the shelf for Dune."},
                                    SEARCH, {"say": "Dune is on the shelf."}),
                             "Find Dune")
    assert [event["type"] for event in events] == ["say", "cast", "result", "say"]
    assert events[0] == {"type": "say", "text": "Searching for Dune.", "next_steps": "Search the shelf for Dune."}
    assert events[-1]["text"] == "Dune is on the shelf." and "next_steps" not in events[-1]


async def test_a_plain_say_still_ends_the_turn(summon):
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, {"say": "Hello."}, SEARCH), "Hi")
    assert events == [{"type": "say", "text": "Hello."}]


async def test_a_muddled_reply_is_asked_again_then_given_up_on(summon):
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, "Let me think.", {"say": "Hello."}), "Hi")
        assert events == [{"type": "say", "text": "Hello."}]
        with pytest.raises(MindFailed, match="no usable move"):
            await heard(summon(threads, "Hmm.", '{"cast": "a.b", "say": "both"}'), "Hi")


async def test_a_request_cannot_run_forever(summon):
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, *[SEARCH] * 12), "Loop")
    assert events[-1]["text"].startswith("I stopped after 12 moves without finishing. The last steps were: ")
    assert "worked" in events[-1]["text"]  # what he tried is said, not just that he stopped


async def test_gandalf_reads_his_soul_first_and_grows_it_only_with_the_user_there(summon, home):
    grow = {"grow": "I keep reminders short; Krishna likes them that way."}
    async with summon.threads() as (threads, _, _):
        first = summon(threads, grow, {"say": "I am Gandalf."})
        events = await heard(first, "Who are you?")
        assert first.mind.systems[0].startswith("# My soul") and first.mind.systems[0].index("I am Gandalf.") < first.mind.systems[0].index("these rules win")
        assert events[0] == {"type": "grew", "text": grow["grow"]}
        assert "## Who I am becoming" in home.soul.read() and grow["grow"] in home.soul.read()
        alone = summon(threads, {"grow": "I act alone now."}, {"say": "Done."})
        async with alone.door.turn(away=True):
            await heard(alone, "a Signal Fire's spell")
        assert "Not grown: your soul changes only while the user is here." in alone.mind.asked[1]
    assert "I act alone now." not in home.soul.read()
    assert home.record.entries("soul")[0]["grew"] == grow["grow"]


async def test_a_done_event_is_marked_once_the_user_says_so(summon, home):
    home.chronicle.write("Dentist at 10 a.m.", "soon", on=str(date.today() + timedelta(days=1)))
    done = {"cast": "chronicle.done", "inputs": {"scroll": "soon", "words": "Dentist"}}
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, done, {"say": "Marked."}), "The dentist is done")
    assert [e["ok"] for e in events if e["type"] == "result"] == [True]
    assert home.chronicle.upcoming() == [] and "Dentist at 10 a.m. (done)" in home.chronicle.read()
    assert summon.door.gate.asked[-1].startswith("Approve this write?\nchronicle.done")


async def test_gandalf_reads_the_chats_and_rewrites_a_scroll_once_the_user_approves(summon, home):
    chat = home.chats.new()["id"]
    home.chats.add(chat, {"type": "user", "text": "Roses go in the south bed"})
    listing = {"cast": "chats.list", "inputs": {"since": "", "limit": ""}}
    reading = {"cast": "chats.read", "inputs": {"chat": chat, "start": "0", "count": ""}}
    rewrite = {"cast": "chronicle.rewrite", "inputs": {"scroll": "garden", "notes": "Roses go in the south bed"}}
    async with summon.threads() as (threads, _, _):
        events = await heard(summon(threads, listing, reading, rewrite, {"say": "Consolidated."}),
                             "Go through my chats and tidy my garden scroll")
    assert [event["ok"] for event in events if event["type"] == "result"] == [True, True, True]
    assert summon.door.gate.asked[-1].startswith("Approve this write?\nchronicle.rewrite")
    garden = home.chronicle.scrolls()["garden"]
    assert "Roses go in the south bed" in garden and "unconfirmed" not in garden  # read from a chat, but the user approved the text


async def test_the_mail_rule_uses_the_mail_runes_on_the_sheet(summon):
    async with summon.threads() as (threads, _, _):
        gandalf = summon(threads, {"say": "Ready."})
        await heard(gandalf, "Hello")
    rules = gandalf.mind.systems[0]
    assert "cast `web.search` before you say" in rules
    assert "cast `chronicle.remember` first, then search" in rules
    assert "watching a film at 8 pm" in rules
    assert "`remind` is the words said when the fire goes off" in rules
    assert "Put the delay or clock time in `when`" in rules
    assert "I look it up and then I explain" in rules
    assert "put that work in `next_steps`" in rules
    assert "If `next_steps` is empty and you are not casting a rune, the turn ends." in rules
    assert "For mail, cast the mail runes the sheet lists for the account the user means" in rules
    assert "If they did not name an account, use a connected mail thread" in rules
    assert "outlook.inbox" not in rules
    assert "mailbox" not in rules.lower()


async def test_the_prompt_keeps_a_stable_prefix_and_puts_the_clock_last(summon):
    class Shown(ScriptedMind):
        def __init__(self, *replies):
            super().__init__(*replies)
            self.turns = []

        async def ask(self, system, prompt, shape):
            self.turns.append([message.text for message in prompt])
            self.shown = self.turns[-1]
            return await super().ask(system, prompt, shape)

    async with summon.threads() as (threads, _, _):
        mind = Shown(wire(SEARCH), wire({"say": "Dune is rated 4.3."}))
        gandalf = Gandalf(mind, threads, summon.home, summon.door)
        await heard(gandalf, "How is Dune rated?")
        opening, first = mind.turns
        mind.replies.append(wire({"say": "Still 4.3."}))
        await heard(gandalf, "And again?")
        later = mind.shown
    sheet, *talk, clock = first
    assert "\nRunes:\n" in sheet and "Now:" not in sheet
    assert sheet.index("\nRunes:\n") < sheet.index("\nSpells:\n") < sheet.index("\nSignal Fires:\n") < sheet.index("\nChronicle:\n")
    assert "\nNow: " in clock and clock.index("Now:") < clock.index("Your next move:")
    assert "cast web.search before you say" in opening[-1]
    assert "cast web.search before you say" not in clock  # after a cast, the reminder is gone
    assert later[0] == sheet  # the prefix holds across moves
    assert later[1:1 + len(talk)] == talk  # talk only grows
    assert "cast web.search before you say" in later[-1]  # a new turn still asks for the lookup first
    runes = sheet.split("\nSpells:\n")[0]
    assert "\nbrowser\n- browser." in runes and "\nfiles\n- files." in runes
    assert runes.index("\nbrowser\n") < runes.index("\nfiles\n") < runes.index("\nbookshelf\n")
    names = [line.split("(")[0] for line in runes.splitlines() if line.startswith("- ")]
    assert names[:1] and "- bookshelf.search_books(query): " in sheet
    assert "does not send the form" in sheet and "ask first" in sheet
    assert "maker publishes a server" in sheet
    assert "Ordinary clicks run" in sheet and "Then read it, or click and type on it" in sheet
    assert "- outlook.connect(" in sheet and "- outlook.inbox(" not in sheet
    assert '    fields: the form as JSON, each field\'s label to its value, such as {"First name": "Ana"' in sheet
    assert "    text: what to type; empty when typing a secret" in sheet
