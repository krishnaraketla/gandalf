from datetime import date, timedelta

import pytest

from gandalf.chronicle import AHEAD, SOON, TODAY

TOMORROW = date.today() + timedelta(days=1)
YESTERDAY = date.today() - timedelta(days=1)


def test_a_new_home_starts_with_the_standard_scrolls_empty(home):
    scrolls = home.chronicle.scrolls()
    assert list(scrolls) == ["user", "ahead", "soon", "today"] and all(text == "" for text in scrolls.values())
    assert "Scroll soon:\n(nothing yet)" in home.chronicle.read()


def test_the_today_scroll_keeps_only_todays_notes_and_clears_the_rest(home):
    chronicle = home.chronicle
    chronicle.root.mkdir(parents=True, exist_ok=True)
    (chronicle.root / f"{TODAY}.md").write_text(f"- {YESTERDAY}: Thinking about the garden layout\n")
    chronicle.write("Datadog event at 6:30 p.m., leave by 6:00", TODAY)
    assert "garden layout" not in chronicle.read()  # an earlier day's note is not read
    assert "Datadog event" in chronicle.read()
    assert "garden layout" not in (chronicle.root / f"{TODAY}.md").read_text()  # and is cleared when the scroll is written


def test_an_upcoming_event_is_kept_until_its_day_has_passed(home):
    chronicle = home.chronicle
    chronicle.write("Dentist at 10 a.m.", SOON, on=str(TOMORROW))
    assert "Dentist" in chronicle.read()
    chronicle.root.mkdir(parents=True, exist_ok=True)
    (chronicle.root / f"{AHEAD}.md").write_text(f"- {YESTERDAY}: Conference in Boston\n")
    assert "Conference" not in chronicle.read()  # its day has passed


@pytest.mark.parametrize("scroll", [SOON, AHEAD])
def test_an_event_needs_the_day_it_happens(home, scroll):
    with pytest.raises(ValueError, match="needs the day it happens"):
        home.chronicle.write("Something on some day", scroll)


def test_a_lasting_fact_in_the_user_scroll_is_kept_from_day_to_day(home):
    chronicle = home.chronicle
    chronicle.root.mkdir(parents=True, exist_ok=True)
    (chronicle.root / "user.md").write_text(f"- {date.today() - timedelta(days=30)}: Works 9 to 5\n")
    chronicle.write("Loves Dune")
    assert "Works 9 to 5" in chronicle.read() and "Loves Dune" in chronicle.read()


def test_upcoming_lists_the_open_notes_by_the_day_they_fall_on(home):
    chronicle = home.chronicle
    chronicle.write("Dentist at 10 a.m.", SOON, on=str(TOMORROW))
    chronicle.write("Vet on the 16th", SOON, on=str(TOMORROW), unconfirmed=True)
    chronicle.write("Conference in Boston", AHEAD, on=str(date.today() + timedelta(days=20)))
    chronicle.write("Old event", AHEAD, on=str(YESTERDAY))
    chronicle.write("Idea: a reading list", TODAY)
    items = chronicle.upcoming()
    assert [item["text"] for item in items] == ["Idea: a reading list", "Dentist at 10 a.m.", "Vet on the 16th", "Conference in Boston"]
    vet = items[2]
    assert vet["unconfirmed"] and vet["scroll"] == SOON and vet["on"] == str(TOMORROW)
    assert vet["line"] == f"{TOMORROW} (unconfirmed: came after outside content): Vet on the 16th"


def test_a_done_note_stays_in_its_scroll_but_leaves_the_horizon(home):
    chronicle = home.chronicle
    chronicle.write("Dentist at 10 a.m.", SOON, on=str(TOMORROW))
    assert chronicle.done(SOON, "Dentist at 10") == 1
    assert chronicle.upcoming() == []
    chronicle.done(SOON, "Dentist at 10")  # marking it again does not mark it twice
    assert chronicle.read().count("(done)") == 1 and "Dentist at 10 a.m. (done)" in chronicle.read()


def test_only_the_horizon_scrolls_can_be_marked_done(home):
    with pytest.raises(ValueError, match="only today, soon and ahead"):
        home.chronicle.done("user", "Likes tulips")


def test_replace_rewrites_the_scroll_and_dates_lines_that_have_no_day(home):
    chronicle = home.chronicle
    chronicle.write("Old note", "garden")
    assert chronicle.replace("garden", ["Roses go in the south bed", "- Tulips in the north bed"]) == 2
    assert "Old note" not in chronicle.read()
    assert f"- {date.today()}: Roses go in the south bed" in chronicle.read()


def test_an_event_in_soon_needs_its_day_when_the_scroll_is_rewritten(home):
    with pytest.raises(ValueError, match="needs the day"):
        home.chronicle.replace(SOON, ["Dentist at 10"])
    home.chronicle.replace(SOON, [f"{TOMORROW}: Dentist at 10"])
    assert home.chronicle.upcoming()[0]["text"] == "Dentist at 10"
