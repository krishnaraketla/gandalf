from datetime import date, timedelta

import pytest

from gandalf.agent.gandalf import Gandalf
from gandalf.agent.sheet import coming
from gandalf.agent.threads import open_threads
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.horizon.adopt import adopt
from gandalf.minds.scripted import ScriptedMind

from conftest import wire

TODAY = date.today()
TOMORROW = TODAY + timedelta(days=1)


def starts(horizon, first, last):
    return [item["start"] for item in horizon.between(date.fromisoformat(first), date.fromisoformat(last))]


def test_an_event_is_held_on_its_day_and_kept_after_it_has_passed(home):
    home.horizon.add(title="Dentist", start="2026-01-05 10:00", end="11:00", where="Main St")
    [item] = home.horizon.between(date(2026, 1, 1), date(2026, 1, 31))
    assert (item["start"], item["end"], item["where"]) == ("2026-01-05 10:00", "2026-01-05 11:00", "Main St")
    assert home.horizon.upcoming() == []


@pytest.mark.parametrize("repeats, held", [
    ("daily", ["2026-01-30", "2026-01-31", "2026-02-01", "2026-02-02"]),
    ("weekdays", ["2026-01-30", "2026-02-02"]),
    ("weekly", ["2026-01-30"]),
])
def test_a_repeating_event_is_worked_out_day_by_day(home, repeats, held):
    home.horizon.add(title="Run", start="2026-01-30", repeats=repeats)
    assert starts(home.horizon, "2026-01-28", "2026-02-02") == held


def test_months_without_the_day_are_passed_over_and_until_ends_it(home):
    home.horizon.add(title="Rent", start="2026-01-31", repeats="monthly", until="2026-05-31")
    assert starts(home.horizon, "2026-01-01", "2026-12-31") == ["2026-01-31", "2026-03-31", "2026-05-31"]


def test_an_event_over_many_days_is_found_from_any_of_them(home):
    home.horizon.add(title="Lisbon", start="2026-01-10", end="2026-01-14")
    assert starts(home.horizon, "2026-01-13", "2026-01-13") == ["2026-01-10"]
    assert starts(home.horizon, "2026-01-15", "2026-01-20") == []


def test_one_day_of_a_repeating_event_is_done_or_cancelled_alone(home):
    run = home.horizon.add(title="Run", start=str(TODAY), repeats="daily")
    assert home.horizon.mark(run.id) == str(TODAY)
    home.horizon.cancel(run.id, str(TOMORROW))
    assert home.horizon.upcoming()[0]["on"] == str(TODAY + timedelta(days=2))
    home.horizon.mark(run.id, str(TODAY), done=False)
    assert home.horizon.upcoming()[0]["on"] == str(TODAY)
    home.horizon.cancel(run.id)
    assert home.horizon.events() == []


def test_a_moved_event_keeps_its_length(home):
    trip = home.horizon.add(title="Flight", start="2026-01-10 22:00", end="2026-01-11 06:30")
    assert home.horizon.change(trip.id, start="2026-01-12 23:00").end == "2026-01-13 07:30"
    assert home.horizon.change(trip.id, start="2026-01-12").end == ""  # all day now: there is no hour to keep


@pytest.mark.parametrize("said, why", [
    ({"start": "tomorrow"}, "a time must look like"), ({"start": "2026-02-30"}, "day"), ({"start": ""}, "needs the day"),
    ({"start": "2026-01-05 10:00", "end": "09:00"}, "cannot end before"), ({"start": "2026-01-05", "end": "2026-01-05 10:00"}, "both"),
    ({"start": "2026-01-05", "repeats": "often"}, "repeats must be"), ({"start": "2026-01-05", "until": "2026-02-05"}, "until is"),
])
def test_an_event_that_makes_no_sense_is_refused(home, said, why):
    with pytest.raises(ValueError, match=why):
        home.horizon.add(title="Odd", **said)
    assert home.horizon.events() == []


def test_an_event_is_only_looked_for_among_the_events(home):
    with pytest.raises(ValueError, match="there is no event"):
        home.horizon.get("../record")


def test_an_older_homes_notes_are_brought_in_once(home):
    scrolls = home.chronicle.root
    scrolls.mkdir(parents=True)
    (scrolls / "soon.md").write_text(f"- {TOMORROW}: Dentist at 10 a.m.\n- {TODAY}: Post the parcel (done)\n")
    (scrolls / "ahead.md").write_text(f"- {TOMORROW} (unconfirmed: came after outside content): Fair\n")
    adopt(home.horizon, scrolls)
    adopt(home.horizon, scrolls)
    assert [(item["title"], item["unconfirmed"]) for item in home.horizon.upcoming()] == [("Dentist at 10 a.m.", False), ("Fair", True)]
    assert len(home.horizon.events()) == 3 and set(home.chronicle.scrolls()) == {"user", "today"}
    assert "Dentist" in (scrolls / "soon.moved").read_text()  # set aside, not deleted


async def turn(home, *moves, approve=True, heard=False):
    """One turn of Gandalf's with these moves. Returns what each rune said, and what the user was asked."""
    door = Doorkeeper(FixedGate(approve))
    async with open_threads(home, door) as (threads, _, _):
        gandalf = Gandalf(ScriptedMind(*(wire(move) for move in [*moves, {"say": "Done."}])), threads, home, door)
        if heard:
            from gandalf.minds.mind import Message
            gandalf.talk.append(Message("outside", "a web page"))
        events = [event async for event in gandalf.hear("Look after my calendar")]
    return [event["text"] for event in events if event["type"] == "result"], door.gate.asked


def cast(rune, **inputs):
    return {"cast": f"horizon.{rune}", "inputs": inputs}


async def test_what_the_user_asks_for_is_added_changed_and_done_with_no_second_yes(home):
    [said], asked = await turn(home, cast("add", title="Dentist", start=f"{TOMORROW} 10:00"))
    assert "Dentist" in said and asked == []
    id = home.horizon.events()[0].id
    results, asked = await turn(home, cast("change", event=id, start=f"{TOMORROW} 15:00", where="Main St"),
                                cast("add", title="Call", start=f"{TOMORROW} 15:30"), cast("done", event=id))
    assert asked == [] and "It overlaps" in results[1] and "Dentist" in results[1]
    event = home.horizon.get(id)
    assert (event.start, event.where, event.done) == (f"{TOMORROW} 15:00", "Main St", [str(TOMORROW)])
    assert "Dentist" not in str(home.record.entries("horizon"))  # the Record never has the words


@pytest.mark.parametrize("approve", [True, False])
async def test_cancelling_shows_the_event_and_asks(home, approve):
    id = home.horizon.add(title="Dentist", start=f"{TOMORROW} 10:00").id
    _, asked = await turn(home, cast("cancel", event=id), approve=approve)
    assert "Dentist" in asked[0] and bool(home.horizon.events()) is not approve


async def test_after_outside_content_an_event_is_unconfirmed_and_a_change_asks(home):
    await turn(home, cast("add", title="Prize giving", start=str(TOMORROW)), heard=True)
    event = home.horizon.events()[0]
    assert event.unconfirmed
    results, asked = await turn(home, cast("change", event=event.id, title="Pay the prize fee"), cast("done", event=event.id), heard=True, approve=False)
    assert len(asked) == 2 and all(said.startswith("Not done") for said in results) and home.horizon.get(event.id) == event
    await turn(home, cast("change", event=event.id))  # only its id: the user agreed
    assert not home.horizon.get(event.id).unconfirmed


async def test_gandalf_looks_at_any_days_and_sees_the_nearest_events_before_each_move(home):
    home.horizon.add(title="Yoga", start="2026-01-06 18:00", repeats="weekly", until="2026-01-20")
    [found, none], _ = await turn(home, cast("list", start="2026-01-01", end="2026-01-31"), cast("list", start="2026-01-01", end="2026-01-31", words="dentist"))
    assert found.count("Yoga") == 3 and none.startswith("Nothing on the Horizon")
    assert coming(home) == "(nothing yet)"  # it is over
    for number in range(32):
        home.horizon.add(title=f"Thing {number}", start=str(TOMORROW))
    assert coming(home).count("Thing") == 30 and "(and 2 later" in coming(home)
