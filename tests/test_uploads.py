"""Files the user attaches in the chat, and the words Gandalf reads in them."""

import zipfile

import pytest
from openpyxl import Workbook
from playwright.async_api import async_playwright
from pptx import Presentation
from starlette.testclient import TestClient

from gandalf.minds.scripted import ScriptedMind
from gandalf.native.files.text import text
from gandalf.spellbook import Spell
from gandalf.web import uploads
from gandalf.web.app import build

from conftest import wire

HERE = "http://127.0.0.1"
OWN = {"origin": HERE}
CALENDAR = b"BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:a\r\nDTSTART;VALUE=DATE:20260105\r\nSUMMARY:Dentist\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"


async def named(_):
    return "A calendar"


@pytest.fixture
def page(home):
    moves = [{"cast": "horizon.bring_in", "inputs": {"path": "uploads/work.ics"}}, {"say": "It is on your Horizon."}]
    with TestClient(build(home, lambda: ScriptedMind(*map(wire, moves)), titler=named), base_url=HERE) as client:
        yield client


def give(page, name, data=b"hello", headers=OWN):
    return page.post("/upload", params={"name": name}, content=data, headers=headers)


def test_a_file_is_kept_under_a_plain_name_and_never_over_another(page, home):
    assert [give(page, "My report.pdf").json()["path"] for _ in range(2)] == ["uploads/My-report.pdf", "uploads/My-report-2.pdf"]
    for name in ("../../soul.md", "/etc/passwd", ".env", "a]\nb.txt", ""):
        path = home.workspace / give(page, name).json()["path"]
        assert path.resolve().parent == (home.workspace / "uploads").resolve() and path.is_file()
        assert not path.name.startswith(".") and not {"]", "\n"} & {*path.name}


def test_another_site_and_a_file_too_large_are_refused(page, home, monkeypatch):
    assert give(page, "a.txt", headers={"origin": "http://evil.example"}).status_code == 403
    monkeypatch.setattr(uploads, "MOST", 3)
    assert give(page, "a.txt").status_code == 413 and not (home.workspace / "uploads").exists()


def test_an_attached_calendar_is_brought_onto_the_horizon(page, home):
    path = give(page, "work.ics", CALENDAR).json()["path"]
    with page.websocket_connect("ws://127.0.0.1/chat", headers=OWN) as socket:
        socket.send_json({"text": f"Add this to my calendar\n[file: {path}]"})
        while (event := socket.receive_json())["type"] != "approval":
            pass
        assert "1 event" in event["text"]
        socket.send_json({"approved": True, "card": event["card"]})
        while socket.receive_json()["type"] != "say":
            pass
    assert [event.title for event in home.horizon.events()] == ["Dentist"]


def test_the_words_of_office_files_are_read(tmp_path):
    book, show = Workbook(), Presentation()
    book.active.append(["Rent", 900])
    book.save(tmp_path / "a.xlsx")
    show.slides.add_slide(show.slide_layouts[0]).shapes.title.text = "Plans"
    show.save(tmp_path / "a.pptx")
    with zipfile.ZipFile(tmp_path / "a.docx", "w") as inside:
        inside.writestr("word/document.xml", "<w:p><w:t>Dear Ada &amp; Sam</w:t></w:p><w:p><w:t>Hello</w:t></w:p>")
    assert "Rent,900" in text(tmp_path / "a.xlsx") and "Plans" in text(tmp_path / "a.pptx")
    assert text(tmp_path / "a.docx") == "Dear Ada & Sam\nHello\n"


async def test_a_pdf_is_read_and_what_has_no_words_says_so(tmp_path):
    async with async_playwright() as play:
        page = await (await play.chromium.launch()).new_page()
        await page.set_content("<p>Hello Ada</p>")
        await page.pdf(path=tmp_path / "a.pdf")
    assert "Hello Ada" in text(tmp_path / "a.pdf")
    (tmp_path / "b.pdf").write_bytes(b"not a pdf")
    (tmp_path / "c.png").write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
    for name, why in (("b.pdf", "damaged"), ("c.png", "no text")):
        with pytest.raises(ValueError, match=why):
            text(tmp_path / name)


def test_a_spell_is_cast_with_its_files(home):
    home.spellbook.save(Spell(name="sum_up", words="Sum this up"))
    assert home.spellbook.words_for("/sum_up\n[file: uploads/a.pdf]") == ("Sum this up\n[file: uploads/a.pdf]", "sum_up")
    assert home.spellbook.words_for("/sum_up") == ("Sum this up", "sum_up")
