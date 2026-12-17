"""The browser's runes on a page with every kind of control: what is free, what asks, and what it says back."""

import importlib

import httpx
import pytest

from test_runes_more import casting
from tests.fixture.lab import build
from tests.fixture.serving import serving
from gandalf import native
from gandalf.home import Home
from gandalf.native.browser import checkout, dire
from gandalf.strongbox import MemoryStrongbox


@pytest.fixture
def lab():
    with serving(build) as url:
        yield url


@pytest.fixture
def home(tmp_path):
    return Home(tmp_path, MemoryStrongbox())


async def said(cast) -> str:
    """What the lab's own line says now, from reading the page."""
    return (await cast("browser.read"))[1].split("Lab\n", 1)[1].split("\n", 2)[1]


async def test_tabs_history_and_reload_are_free_and_a_sent_form_is_never_sent_again(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        assert await cast("browser.click", target="Elsewhere") == (True, f"Clicked 'Elsewhere'. That opened a new tab. Now on {lab}/other: Other")
        assert await cast("browser.tabs") == (True, f"1. Lab  {lab}/\n2. Other  {lab}/other  (you are here)")
        assert await cast("browser.switch_tab", number="1") == (True, f"On tab 1. Now on {lab}/: Lab")
        assert await cast("browser.switch_tab", number="3") == (False, "Not done: there is no tab 3; there are 2")
        await cast("browser.switch_tab", number="2")
        assert await cast("browser.close_tab") == (True, f"Closed the tab. Now on {lab}/: Lab")
        assert await cast("browser.close_tab") == (False, "Not done: this is the only tab; open another page in it instead")
        assert await cast("browser.new_tab", url=f"{lab}/other") == (True, f"Opened {lab}/other in a new tab: Other")
        assert (await cast("browser.new_tab", url="file:///etc/passwd"))[1] == "Not done: file:///etc/passwd is not a web address"
        assert (await cast("browser.tabs"))[1].count("\n") == 1  # the refused address opened no tab
        await cast("browser.close_tab")

        await cast("browser.open", url=f"{lab}/other")
        assert await cast("browser.back") == (True, f"Back on {lab}/: Lab")
        assert await cast("browser.forward") == (True, f"Forward on {lab}/other: Other")
        assert (await cast("browser.forward"))[1] == f"There is no page to go forward to. Still on {lab}/other: Other"
        assert await cast("browser.reload") == (True, f"Reloaded. Now on {lab}/other: Other")

        await cast("browser.back")
        await cast("browser.click", target="Order")  # sends the form once
        assert await cast("browser.reload") == (True, f"Reloaded. Now on {lab}/posted: Thanks")
        assert "Orders received: 1" in (await cast("browser.read"))[1]
        asked = cast.door.gate.asked
    assert asked == []  # opening, tabs, history, reloading and an ordinary click ask nothing
    assert len(httpx.get(f"{lab}/__posts").json()) == 1


async def test_a_form_is_filled_without_asking_and_what_is_typed_is_never_read_back(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        listed = (await cast("browser.fields"))[1]
        assert "text  Full name  [empty]" in listed and "select  Colour  [[chosen] Red | Green | Black]" in listed
        assert "checkbox  Send me news  [not ticked]" in listed and "button  Order" in listed
        assert "text  Card number  [empty]  (in a frame from http://127.0.0.1:" in listed

        form = '{"Full name": "Ana Lima", "Colour": "green", "Send me news": true, "Large": "yes"}'
        ok, done = await cast("browser.fill", fields=form)
        assert ok and done == f"Filled in 'Full name', 'Colour', 'Send me news', 'Large'. The form is not sent yet. Now on {lab}/: Lab"
        assert cast.door.gate.asked == []
        listed = (await cast("browser.fields"))[1]
        assert "text  Full name  [filled]" in listed and "[chosen] Green" in listed and "Send me news  [ticked]" in listed
        assert "Ana Lima" not in listed  # what is typed in a field is never read back

        before = len(cast.door.gate.asked)
        for fields, why in [('{"Password": "hunter2"}', "'Password': a password field is filled with browser.type"),
                            ('{"Colour": "Purple"}', "'Colour': the list has no option 'Purple'; it has: Red, Green, Black"),
                            ('{"Colour": "Black"}', "'Colour': 'Black' cannot be chosen in this list"),
                            ('{"Large": "no"}', "'Large': a radio button is unticked by choosing another one"),
                            ('{"Order": "x"}', "'Order': it is a button or link; click it with browser.click"),
                            ('{"Full name": "Ana", "Card number": "4242"}', "those fields are in different frames"),
                            ("Full name = Ana", "fields is not JSON")]:
            ok, problem = await cast("browser.fill", fields=fields)
            assert not ok and why in problem, problem
        assert (await cast("browser.select", target="Colour", choice="Purple"))[1].startswith("Not done: the list has no option 'Purple'")
        assert (await cast("browser.select", target="Full name", choice="x"))[1] == "Not done: 'Full name' is not a drop-down list; click it, then click the option"
        assert (await cast("browser.tick", target="Small", ticked="no"))[1] == "Not done: 'Small': a radio button is unticked by choosing another one"
        assert (await cast("browser.tick", target="Full name", ticked="yes"))[1] == "Not done: 'Full name': it is not a checkbox, radio button or switch"
        assert len(cast.door.gate.asked) == before  # nothing that would fail was asked

        assert await cast("browser.select", target="Colour", choice="Red") == (True, f"Chose 'Red' in 'Colour'. Now on {lab}/: Lab")
        assert await cast("browser.tick", target="Send me news", ticked="no") == (True, f"Unticked 'Send me news'. Now on {lab}/: Lab")
        assert cast.door.gate.asked == []
        await cast("browser.click", target="Order")
    assert httpx.get(f"{lab}/__posts").json() == ["name=Ana+Lima&pw=&colour=r&size=l"]
    async with casting(home, approve=False) as cast:
        await cast("browser.open", url=lab)
        assert (await cast("browser.fill", fields='{"Full name": "Ben"}'))[0]
        assert "Full name  [filled]" in (await cast("browser.fields"))[1]
        assert await cast("browser.click", target="Place order") == (False, "Not done: the user did not approve it.")


async def test_the_pointer_hovers_freely_and_asks_before_it_clicks_or_drags(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        assert "Secret menu item" not in (await cast("browser.read"))[1]
        assert await cast("browser.hover", target="Menu") == (True, "The pointer is on 'Menu'.")
        assert "Secret menu item" in (await cast("browser.read"))[1]
        assert await cast("browser.scroll_to", target="The very bottom") == (True, "Scrolled to 'The very bottom'.")
        asked = len(cast.door.gate.asked)
        assert asked == 0
        assert (await cast("browser.double_click", target="Double me"))[0] and await said(cast) == "doubled"
        assert (await cast("browser.right_click", target="Right me"))[0] and await said(cast) == "righted"
        assert (await cast("browser.drag", source="Card", target="Done column"))[0] and await said(cast) == "dropped"
        assert cast.door.gate.asked == []
        assert "<a href" not in (links := (await cast("browser.links"))[1])
        assert f"Report  {lab}/report.csv" in links and f"Elsewhere  {lab}/other" in links
    async with casting(home, approve=False) as cast:
        await cast("browser.open", url=lab)
        assert (await cast("browser.double_click", target="Double me"))[0] and await said(cast) == "doubled"


async def test_dialogs_are_dismissed_and_told_unless_an_accept_was_approved_for_that_site(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        ok, done = await cast("browser.click", target="Delete everything")
        assert done.endswith("\nThe page showed a dialog: confirm 'Delete everything?', dismissed") and await said(cast) == "kept"
        assert (await cast("browser.click", target="Save"))[1].endswith("The page showed a dialog: alert 'Saved!', closed")

        assert await cast("browser.answer_dialog", answer="accept", text="") == (
            True, "The next dialog this site shows in the next two minutes will be accepted. Now do what makes the page show it.")
        assert cast.door.gate.asked == []  # accepting an ordinary dialog never asks
        assert (await cast("browser.click", target="Save"))[1].endswith("alert 'Saved!', closed")  # an alert does not spend it
        assert (await cast("browser.click", target="Delete everything"))[1].endswith("confirm 'Delete everything?', accepted")
        assert await said(cast) == "deleted"
        assert (await cast("browser.click", target="Delete everything"))[1].endswith("dismissed")  # one accept, one dialog

        await cast("browser.answer_dialog", answer="accept", text="Ana")
        assert (await cast("browser.click", target="Ask my name"))[1].endswith("prompt 'Your name?', accepted, answering 'Ana'")
        assert await said(cast) == "named Ana"

        await cast("browser.answer_dialog", answer="accept", text="")
        await cast("browser.open", url=lab.replace("127.0.0.1", "localhost"))  # the same page, but another site
        assert (await cast("browser.click", target="Delete everything"))[1].endswith("dismissed")

        await cast("browser.answer_dialog", answer="accept", text="")
        before = len(cast.door.gate.asked)
        assert await cast("browser.answer_dialog", answer="dismiss", text="") == (True, "The next dialog will be dismissed.")
        assert len(cast.door.gate.asked) == before  # dismissing never asks
        assert (await cast("browser.click", target="Delete everything"))[1].endswith("dismissed")
        assert (await cast("browser.answer_dialog", answer="maybe", text=""))[1] == "Not done: 'maybe' is neither accept nor dismiss"
    async with casting(home, approve=False) as cast:
        await cast("browser.open", url=lab)
        assert (await cast("browser.answer_dialog", answer="accept", text=""))[0]
        assert (await cast("browser.click", target="Delete everything"))[1].endswith("accepted")


async def test_paying_asks_and_the_confirm_that_follows_is_part_of_that_approval_while_an_ordinary_one_is_not(home, lab):
    for words in ("Place your order", "Place order for $5?", "Pay", "Pay inside", "Buy now", "Purchase", "Send", "Send a message", "Publish", "Post a comment", "Delete my account"):
        assert dire(words), words
    for words in ("Add to cart", "Send me news", "Payment methods", "Purchase history", "Order", "Continue", "Delete everything?"):
        assert not dire(words), words
    assert checkout(f"{lab}/checkout") and not checkout(f"{lab}/pay.html") and not checkout(f"{lab}/")

    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        await cast("browser.answer_dialog", answer="accept", text="")
        done = await cast("browser.click", target="Continue")  # its confirm is a payment, which a free accept does not cover
        assert done[1].endswith("confirm 'Place order for $5?', dismissed") and await said(cast) == "unpaid"
        assert cast.door.gate.asked == []
        placed = await cast("browser.click", target="Place order")
        assert "confirm 'Place order for $5?', accepted" in placed[1] and await said(cast) == "paid"
        assert cast.door.gate.asked == [f"Approve this in the browser?\n  click 'Place order'\n  on {lab}/"]

        await cast("browser.open", url=f"{lab}/checkout")
        assert (await cast("browser.click", target="Continue"))[0]
        assert cast.door.gate.asked[-1] == f"Approve this in the browser?\n  click 'Continue'\n  on {lab}/checkout"
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        async with cast.door.turn(away=True):
            assert await cast("browser.click", target="Order") == (False, "Not done: nobody is watching, so the browser only looks.")


async def test_frames_are_reached_and_the_card_names_the_frames_site(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        await cast("browser.wait_for", what="Pay inside", seconds="5", gone="")
        assert "[a frame from " in (await cast("browser.read"))[1]
        assert (await cast("browser.click", target="Pay inside"))[0]
        assert cast.door.gate.asked[-1] == f"Approve this in the browser?\n  click 'Pay inside'\n  on {lab}/, inside a frame from {lab}"
        assert "Paid inside" in (await cast("browser.read"))[1]
        assert (await cast("browser.type", target="Card number", text="4242", secret=""))[0]
        assert cast.door.gate.asked == [f"Approve this in the browser?\n  click 'Pay inside'\n  on {lab}/, inside a frame from {lab}"]


async def test_downloads_and_pdfs_come_into_the_workspace_without_asking(home, lab, monkeypatch):
    monkeypatch.setattr(importlib.import_module("gandalf.native.browser.download"), "WAITED", 2_000)
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        ok, got = await cast("browser.download", target="Report")
        assert (ok, got) == (True, "Downloaded downloads/report.csv (18 bytes) [file: downloads/report.csv]")
        assert (await cast("browser.download", target="Report"))[1].startswith("Downloaded downloads/report (2).csv")
        assert (home.workspace / "downloads/report.csv").read_text() == "book,stars\nDune,5\n"
        assert cast.door.gate.asked == []
        assert await cast("browser.download", target="Full name") == (False, "Not done: clicking 'Full name' started no download")

        assert await cast("browser.save_pdf", path="receipts/lab") == (True, f"Saved {lab}/ as receipts/lab.pdf [file: receipts/lab.pdf]")
        assert (home.workspace / "receipts/lab.pdf").read_bytes()[:5] == b"%PDF-"
        assert (await cast("browser.save_pdf", path="receipts/lab.pdf"))[0]
        assert (await cast("browser.save_pdf", path="../outside.pdf"))[1] == "Not done: ../outside.pdf is outside the workspace"
    assert [entry["file"] for entry in home.record.entries("browser_download")] == ["downloads/report.csv", "downloads/report (2).csv"]
    async with casting(home, approve=False) as cast:
        await cast("browser.open", url=lab)
        assert (await cast("browser.save_pdf", path="kept/no.pdf"))[0]
        assert (await cast("browser.download", target="Report"))[1].startswith("Downloaded downloads/report (3).csv")
    assert (home.workspace / "kept/no.pdf").is_file() and len(list((home.workspace / "downloads").iterdir())) == 3


async def test_waiting_for_something_to_appear_or_go(home, lab):
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        ok, waited = await cast("browser.wait_for", what="Ready now", seconds="5", gone="")
        assert ok and waited.startswith("'Ready now' is there after")
        assert await cast("browser.wait_for", what="Ready now", seconds="0.5", gone="yes") == (False, "Not done: 'Ready now' was still there after 0.5 seconds.")
        assert (await cast("browser.wait_for", what="Never shown", seconds="0.5", gone="yes"))[1].startswith("'Never shown' is gone after")
        assert await cast("browser.wait_for", what="", seconds="0.1", gone="") == (True, "Waited 0.1 seconds.")
        assert await cast("browser.wait_for", what="x", seconds="soon", gone="") == (False, "Not done: 'soon' is not a number of seconds")
        assert await cast("browser.wait_for", what="x", seconds="nan", gone="") == (False, "Not done: 'nan' is not a number of seconds")
        assert not cast.door.gate.asked


async def test_every_browser_rune_waits_while_the_user_holds_the_browser(home, lab):
    given = {"url": lab, "ticked": "yes", "seconds": "1", "answer": "accept", "fields": '{"Full name": "Ana"}', "path": "a.pdf",
             "number": "1", "direction": "down", "key": "Tab", "gone": "", "text": "", "secret": ""}
    async with casting(home) as cast:
        await cast("browser.open", url=lab)
        cast.kit.sessions["browser"].held = True
        for name, work in native.found()["browser"].items():
            if name == "hand_over":
                continue
            inputs = {key: given.get(key, "Full name") for key in native.inputs(work)}
            assert await cast(f"browser.{name}", **inputs) == (False, "Not done: the user has taken over the browser; wait until they hand it back"), name
        assert not cast.door.gate.asked
