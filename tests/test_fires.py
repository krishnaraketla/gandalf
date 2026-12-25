import fcntl
from datetime import datetime, timedelta

import pytest

from gandalf.agent.threads import open_threads
from gandalf.agent.unattended import lighter
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.signal_fire import due, light_due, light_home, next_burn
from gandalf.spellbook import Fire, Spell

NOON = datetime(2026, 12, 15, 12, 0).astimezone()
MORNING = Fire(name="morning", when="07:30", spell="s")
OFTEN = Fire(name="often", when="every 30m", health="bookshelf")
FLOWERS = Fire(name="flowers", when="2026-12-15 17:00", remind="Buy flowers")


@pytest.mark.parametrize("fire, last, expected", [
    (MORNING, None, True),                                   # never lit, and 07:30 has passed
    (MORNING, NOON - timedelta(hours=20), True),             # last lit yesterday
    (MORNING, NOON - timedelta(hours=4), False),             # already lit today
    (Fire(name="late", when="18:00", spell="s"), None, False),  # not yet 18:00
    (OFTEN, None, True),
    (OFTEN, NOON - timedelta(minutes=29), False),
    (OFTEN, NOON - timedelta(minutes=30), True),
    (FLOWERS, None, False),                                  # not yet 17:00
    (Fire(name="past", when="2026-12-15 11:00", remind="x"), None, True),
    (Fire(name="past", when="2026-12-15 11:00", remind="x"), NOON - timedelta(minutes=5), False),  # once only
    (Fire(name="past", when="2026-12-15 11:00", remind="x"), NOON - timedelta(hours=3), True),  # an older fire's name
])
def test_a_fire_is_due_at_its_time_once(fire, last, expected):
    assert due(fire, last, NOON) is expected


@pytest.mark.parametrize("fire", [
    {"when": "7.30", "spell": "s"}, {"when": "every day", "spell": "s"},      # a time nobody can read
    {"when": "07:30"}, {"when": "07:30", "spell": "s", "health": "bookshelf"},  # nothing to light, or two things
    {"when": "07:30", "spell": "s", "remind": "hi"}, {"when": "2026-02-30 17:00", "remind": "hi"},  # no such day
])
def test_a_fire_that_makes_no_sense_is_rejected(fire):
    with pytest.raises(ValueError):
        Fire(name="odd", **fire)


async def test_each_lighting_is_recorded_and_a_fire_is_not_relit_before_it_is_due(home):
    home.spellbook.save(OFTEN)
    lit = []

    async def light(fire):
        lit.append(fire.name)
        return "all well"

    await light_due(home.spellbook, home.record, light)
    await light_due(home.spellbook, home.record, light)
    assert lit == ["often"] and home.record.entries("fire_out")[0]["outcome"] == "all well"
    await light_due(home.spellbook, home.record, light, datetime.now().astimezone() + timedelta(minutes=31))
    assert lit == ["often", "often"]


async def test_a_fire_that_fails_says_so_and_does_not_stop_the_others(home):
    home.spellbook.save(OFTEN)
    home.spellbook.save(Fire(name="another", when="every 1h", health="bookshelf"))

    async def light(fire):
        if fire.name == "another":
            raise RuntimeError("the mind is unreachable")
        return "fine"

    await light_due(home.spellbook, home.record, light)
    assert [entry["outcome"] for entry in home.record.entries("fire_out")] == [
        "failed: RuntimeError: the mind is unreachable", "fine"]


async def test_a_health_fire_reproves_the_read_runes_and_flags_a_broken_one(home, redesigned):
    door = Doorkeeper(FixedGate(True))
    async with open_threads(home, door) as (threads, sessions, _):
        light = lighter(home, door, None, threads, sessions)
        assert await light(OFTEN) == "get_rating holds, open_book holds, search_books holds"
        sessions["bookshelf"].app.base_url = redesigned  # the site changes under the runes
        assert await light(OFTEN) == "get_rating BROKEN, open_book BROKEN, search_books BROKEN"
        tools = (await threads["bookshelf"].list_tools()).tools
    assert {tool.name for tool in tools} == {"add_to_shelf", "rate_book", "sign_in"}  # broken runes are withdrawn


async def test_a_one_time_reminder_is_told_once_then_goes_out(home):
    home.spellbook.save(FLOWERS)
    told = []

    class Notice:
        async def tell(self, event):
            told.append(event)

    light = lighter(home, Doorkeeper(FixedGate(True)), None, {}, {}, Notice())
    await light_due(home.spellbook, home.record, light, FLOWERS.at - timedelta(minutes=1))
    assert told == [] and home.spellbook.fires() == [FLOWERS]
    await light_due(home.spellbook, home.record, light, FLOWERS.at)
    assert told == [{"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": ""}] and home.spellbook.fires() == []


async def test_a_reminder_is_kept_in_the_chat_it_was_set_from_even_with_no_page_open(home):
    chat = home.chats.new()["id"]
    home.spellbook.save(FLOWERS.model_copy(update={"chat": chat}))
    light = lighter(home, Doorkeeper(FixedGate(True)), None, {}, {})  # no page open
    await light_due(home.spellbook, home.record, light, FLOWERS.at)
    told = home.chats.read(chat)[-1]
    assert told.pop("at") and told == {"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": chat}


@pytest.mark.parametrize("fire, last, expected", [
    (MORNING, NOON - timedelta(hours=4), NOON.replace(hour=7, minute=30) + timedelta(days=1)),  # lit today: tomorrow
    (Fire(name="late", when="18:00", spell="s"), None, NOON.replace(hour=18)),                # later today
    (OFTEN, NOON - timedelta(minutes=10), NOON + timedelta(minutes=20)),
    (OFTEN, None, NOON),                                                                       # due now
    (FLOWERS, None, FLOWERS.at),
])
def test_a_fire_says_when_it_burns_next(fire, last, expected):
    assert next_burn(fire, last, NOON) == expected


def test_each_home_gets_a_scheduler_name_of_its_own(tmp_path):
    from gandalf.home import personal_home
    from gandalf.scheduler import label, plist

    demo = tmp_path / "demo"
    other = tmp_path / "ana"
    assert label(demo) != label(other)
    assert label(demo) == label(demo)
    text = plist(demo, tmp_path / "demo.log")
    assert str(demo.resolve()) in text and label(demo) in text
    assert not personal_home(tmp_path / "evals" / "live" / "sweep")


def test_each_home_keeps_its_own_cron_row(tmp_path):
    from gandalf.scheduler import LIGHT, REPO, crontab

    backup, legacy = "0 1 * * * backup", f"* * * * * {LIGHT} >> $HOME/gandalf-fires.log 2>&1"
    bob, bobby = tmp_path / "bob", tmp_path / "bobby"
    rows = crontab(crontab([backup, legacy], bobby), bob)
    assert rows[:2] == [backup, legacy] and [str(bobby) in rows[2], f"{bob} " in rows[3]] == [True, True]
    assert sorted(crontab(rows, bobby)) == sorted(rows)  # setting a home up again adds nothing and drops nothing
    owner = crontab(rows, REPO / "gandalf-home")
    assert legacy not in owner and len(owner) == len(rows)


async def test_a_home_is_lit_by_one_scheduled_run_at_a_time(home):
    home.spellbook.save(Fire(name="flowers", when="2026-12-15 17:00", remind="Buy flowers"))

    async def light(fire):
        return fire.remind

    evening = datetime(2026, 12, 15, 18, 0).astimezone()
    home.root.mkdir(parents=True, exist_ok=True)
    with (home.root / "fires.lock").open("w") as held:  # another run is lighting this home right now
        fcntl.flock(held, fcntl.LOCK_EX)
        assert await light_home(home.root, home.spellbook, home.record, light, evening) is False
    assert home.record.entries("fire_out") == []
    assert await light_home(home.root, home.spellbook, home.record, light, evening) is True
    assert [entry["outcome"] for entry in home.record.entries("fire_out")] == ["Buy flowers"]
