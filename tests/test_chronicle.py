from datetime import date, timedelta

from gandalf.chronicle import TODAY

YESTERDAY = date.today() - timedelta(days=1)


def test_a_new_home_starts_with_the_standard_scrolls_empty(home):
    scrolls = home.chronicle.scrolls()
    assert list(scrolls) == ["user", "today"] and all(text == "" for text in scrolls.values())
    assert "Scroll today:\n(nothing yet)" in home.chronicle.read()


def test_the_today_scroll_keeps_only_todays_notes_and_clears_the_rest(home):
    chronicle = home.chronicle
    chronicle.root.mkdir(parents=True, exist_ok=True)
    (chronicle.root / f"{TODAY}.md").write_text(f"- {YESTERDAY}: Thinking about the garden layout\n")
    chronicle.write("Datadog event at 6:30 p.m., leave by 6:00", TODAY)
    assert "garden layout" not in chronicle.read()  # an earlier day's note is not read
    assert "Datadog event" in chronicle.read()
    assert "garden layout" not in (chronicle.root / f"{TODAY}.md").read_text()  # and is cleared when the scroll is written


def test_a_lasting_fact_in_the_user_scroll_is_kept_from_day_to_day(home):
    chronicle = home.chronicle
    chronicle.root.mkdir(parents=True, exist_ok=True)
    (chronicle.root / "user.md").write_text(f"- {date.today() - timedelta(days=30)}: Works 9 to 5\n")
    chronicle.write("Loves Dune")
    assert "Works 9 to 5" in chronicle.read() and "Loves Dune" in chronicle.read()


def test_replace_rewrites_the_scroll_and_dates_lines_that_have_no_day(home):
    chronicle = home.chronicle
    chronicle.write("Old note", "garden")
    assert chronicle.replace("garden", ["Roses go in the south bed", "- Tulips in the north bed"]) == 2
    assert "Old note" not in chronicle.read()
    assert f"- {date.today()}: Roses go in the south bed" in chronicle.read()


