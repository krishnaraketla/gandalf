import pytest

from gandalf.gate import Doorkeeper, FixedGate
from gandalf.native import Kit
from gandalf.native.chats.list import list as listing
from gandalf.native.chats.read import read
from gandalf.native.chats.search import search


def kit(home):
    return Kit(home, Doorkeeper(FixedGate(True)))


def talk(home, *said):
    chat = home.chats.new()["id"]
    for kind, text in said:
        home.chats.add(chat, {"type": kind, "text": text})
    return chat


async def test_the_listing_is_newest_first_with_message_counts(home):
    first = talk(home, ("user", "Plan the garden"), ("say", "Noted."))
    second = talk(home, ("user", "Dentist on the 16th"))
    lines = (await listing(kit(home), since="", limit="")).splitlines()
    assert lines[0].startswith(second) and "1 messages" in lines[0]
    assert lines[1].startswith(first) and "2 messages" in lines[1]


async def test_the_listing_filters_by_day_and_limits_its_length(home):
    talk(home, ("user", "Old chat"))
    talk(home, ("user", "New chat one"))
    assert await listing(kit(home), since="2099-01-01", limit="") == "No chats match."
    assert len((await listing(kit(home), since="", limit="1")).splitlines()) == 1


async def test_reading_pages_through_a_chat_and_says_where_to_go_on(home):
    chat = talk(home, *[("user", f"message {number}") for number in range(45)])
    first = (await read(kit(home), chat=chat, start="0", count="")).splitlines()
    assert "messages 0 to 39 of 45, numbered from 0. Read on with start=40." in first[0] and len(first) == 41
    second = await read(kit(home), chat=chat, start="40", count="")
    assert "messages 40 to 44 of 45, numbered from 0." in second and "Read on" not in second


async def test_reading_a_chat_does_not_mark_it_seen(home):
    chat = talk(home, ("user", "Hello"), ("say", "Hi there"))
    assert home.chats.all()[0]["unread"]
    await read(kit(home), chat=chat, start="0", count="")
    assert home.chats.all()[0]["unread"]


async def test_search_finds_words_across_chats_and_inside_one(home):
    garden = talk(home, ("user", "Roses go in the south bed"), ("say", "Noted, roses in the south bed."))
    other = talk(home, ("user", "Dentist on the 16th"))
    across = await search(kit(home), words="roses", chat="")
    assert garden in across and other not in across
    inside = await search(kit(home), words="roses", chat=garden)
    assert inside.splitlines() == ["message 0 (You): Roses go in the south bed",
                                   "message 1 (Gandalf): Noted, roses in the south bed."]


async def test_an_unknown_chat_is_refused(home):
    with pytest.raises(ValueError, match="list them with chats.list"):
        await read(kit(home), chat="0123456789ab", start="0", count="")
