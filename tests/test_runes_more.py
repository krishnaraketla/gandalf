"""The native runes for background work, companions, watching, media, documents and widgets, cast as Gandalf casts them."""

import asyncio
import base64
from contextlib import AsyncExitStack, asynccontextmanager
from types import SimpleNamespace

import pytest
from mcp import Client
from openpyxl import load_workbook
from pptx import Presentation

from conftest import wire
from gandalf import native
from gandalf.agent.keeping import keep
from gandalf.agent.unattended import lighter
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.home import Home
from gandalf.minds.scripted import ScriptedMind
from gandalf.native import media
from gandalf.spellbook import Fire
from gandalf.strongbox import MemoryStrongbox

DOT = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8DwHwAFBQIAX8jx0gAAAABJRU5ErkJggg==")


class Gate(FixedGate):
    """A gate that also keeps what it was told, and hands the browser over when asked."""

    def __init__(self, answer=True, choice=None):
        super().__init__(answer, choice)
        self.told, self.handed = [], []

    async def tell(self, event):
        self.told.append(event)

    async def hand_over(self, why, url):
        self.handed.append((why, url))
        return True


@pytest.fixture
def bare(tmp_path):
    """A home with nothing taught."""
    return Home(tmp_path, MemoryStrongbox())


@asynccontextmanager
async def casting(home, approve=True, minds=()):
    """cast(rune, **inputs) -> (ok, text). minds: what each companion's mind answers, in turn."""
    door = Doorkeeper(Gate(approve))
    scripts = list(minds)
    async with AsyncExitStack() as stack:
        threads = {}
        kit = native.Kit(home, door, later=stack.push_async_callback, threads=threads,
                         summon=lambda: ScriptedMind(*map(wire, scripts.pop(0))))
        for name in native.found():
            threads[name] = await stack.enter_async_context(Client(native.serve(name, kit)))

        async def cast(rune, **inputs):
            thread, _, name = rune.partition(".")
            result = await threads[thread].call_tool(name, inputs)
            return not result.is_error, result.content[0].text

        cast.door, cast.kit = door, kit
        yield cast


async def ended(kit, job: str):
    await asyncio.wait_for(asyncio.shield(kit.jobs[job].task), 30)


async def test_a_background_command_runs_on_is_checked_and_tells_the_chat_when_it_ends(bare):
    chat = bare.chats.new()["id"]
    async with casting(bare) as cast:
        async with cast.door.turn(chat=chat):
            ok, said = await cast("shell.start", command="echo started; sleep 0.3; echo finished")
        assert ok and said.startswith("Started com-"), said
        job = said.split()[1]
        assert "running" in (await cast("shell.check", job=""))[1]
        await ended(cast.kit, job)
        ok, said = await cast("shell.check", job=job)
        assert "done" in said and "exit 0" in said and "finished" in said
        told = cast.door.gate.told[-1]
        assert told["type"] == "done" and told["chat"] == chat and "exit 0" in told["text"]
        assert bare.chats.read(chat)[-1]["type"] == "done"  # kept in the chat it was started from

        ok, said = await cast("shell.start", command="sleep 30")
        long = said.split()[1]
        assert await cast("shell.stop", job=long) == (True, f"Stopped {long}.")
        assert cast.kit.jobs[long].state == "stopped"
        assert await cast("shell.stop", job="com-none") == (False, "Not done: there is no background command com-none; list them with shell.check")
    async with casting(bare, approve=False) as cast:
        assert await cast("shell.start", command="echo no") == (False, "Not done: refused at the approval gate")


async def test_a_companion_works_in_the_background_asks_at_the_users_gate_and_reports_to_the_chat(bare):
    chat = bare.chats.new()["id"]
    work = [{"cast": "files.write", "inputs": {"path": "notes/plan.md", "text": "step one"}}, {"say": "Wrote the plan. [file: notes/plan.md]"}]
    async with casting(bare, minds=[work]) as cast:
        async with cast.door.turn(chat=chat):
            ok, said = await cast("fellowship.send", task="Write a one-line plan to notes/plan.md")
        assert ok and "Sent Companion com-" in said
        job = next(iter(cast.kit.jobs))
        await ended(cast.kit, job)
        assert (bare.workspace / "notes/plan.md").read_text() == "step one"
        assert cast.door.gate.asked[0].startswith(f"Companion {job} asks: Approve this write?")  # the user sees who asks
        ok, said = await cast("fellowship.check", companion=job)
        assert "done" in said and "files.write" in said and "Wrote the plan" in said
        assert bare.chats.read(chat)[-1] | {"at": ""} == {"type": "done", "name": f"Companion {job}", "text": "Wrote the plan. [file: notes/plan.md]",
                                                           "chat": chat, "at": ""}


async def test_a_companion_cannot_send_companions_of_its_own(bare):
    work = [{"cast": "fellowship.send", "inputs": {"task": "again"}}, {"say": "Could not."}]
    async with casting(bare, minds=[work]) as cast:
        await cast("fellowship.send", task="Send another")
        await ended(cast.kit, next(iter(cast.kit.jobs)))
        assert len(cast.kit.jobs) == 1


async def test_a_watching_fire_wakes_only_when_what_it_watches_changes(bare):
    page = bare.workspace / "watched" / "price.txt"
    page.parent.mkdir(parents=True)
    page.write_text("price: 120\nin stock")
    door, told = Doorkeeper(FixedGate(False)), Gate()
    fire = Fire(name="price", when="every 30m", watch="watched/price.txt", remind="The price moved")
    light = lighter(bare, door, None, {}, {}, notice=told)
    assert await light(fire) == "looked at watched/price.txt: nothing new"  # the first look only notes how things are
    assert await light(fire) == "looked at watched/price.txt: nothing new"
    page.write_text("price: 95\nin stock")
    said = await light(fire)
    assert said.startswith("The price moved") and "-price: 120" in said and "+price: 95" in said
    assert told.told[-1]["type"] == "fire"


async def test_watching_asks_first_and_keeps_to_the_workspace_and_the_web(bare):
    asked = Doorkeeper(FixedGate(True))
    done = await keep({"light_fire": "visa", "when": "every 6h", "watch": "https://example.com/visa", "remind": "Visa page changed"}, bare, asked)
    assert done.startswith("Done. visa: watches https://example.com/visa and, when it changes, reminds you")
    assert "It runs with nobody watching" in asked.gate.asked[0]
    assert (await keep({"light_fire": "out", "when": "every 6h", "watch": "../../etc/hosts", "remind": "x"}, bare, asked)).startswith("Not done: ../../etc/hosts is outside the workspace")
    assert (await keep({"light_fire": "once", "when": "2030-01-01 09:00", "watch": "a.txt", "remind": "x"}, bare, asked)).startswith("Not done: Value error, a watch looks again")


class Studio:
    """Stands in for OpenAI's media models."""

    def __init__(self):
        self.calls = []
        written = lambda data: SimpleNamespace(write_to_file=lambda path: open(path, "wb").write(data))
        self.images = SimpleNamespace(generate=self.call("draw", SimpleNamespace(data=[SimpleNamespace(b64_json=base64.b64encode(DOT).decode())])),
                                      edit=self.call("edit", SimpleNamespace(data=[SimpleNamespace(b64_json=base64.b64encode(DOT).decode())])))
        self.audio = SimpleNamespace(speech=SimpleNamespace(create=self.call("speak", written(b"ID3 voice"))),
                                     transcriptions=SimpleNamespace(create=self.call("hear", SimpleNamespace(text="Buy flowers after work."))))
        self.videos = SimpleNamespace(create_and_poll=self.call("film", SimpleNamespace(id="v1", status="completed")),
                                      download_content=self.call("fetch", written(b"\x00\x00\x00 ftypmp4")))

    def call(self, name, reply):
        def made(*args, **kwargs):
            self.calls.append((name, {key: value for key, value in kwargs.items() if key != "image" and key != "file"}))
            return reply
        return made


async def test_media_is_made_in_the_workspace_after_a_yes_and_named_for_the_chat(bare, monkeypatch):
    monkeypatch.setattr(media, "CLIENT", studio := Studio())
    async with casting(bare) as cast:
        assert await cast("media.draw", prompt="a fox in snow", shape="wide", path="images/fox") == (True, "Drew [file: images/fox.png]")
        assert (bare.workspace / "images/fox.png").read_bytes() == DOT
        assert await cast("media.edit_image", path="images/fox.png", prompt="add a scarf", to="") == (True, "Made [file: images/fox-edited.png] from images/fox.png")
        ok, said = await cast("media.speak", text="Good morning", voice="nova", manner="warm", path="")
        assert ok and said.startswith("Recorded a voice note [file: voice/") and said.endswith(".mp3]")
        assert await cast("media.transcribe", path=said.split("[file: ")[1][:-1]) == (True, "Buy flowers after work.")
        assert await cast("media.video", prompt="waves", seconds="8", shape="tall", path="videos/waves.mp4") == (True, "Made a 8-second clip [file: videos/waves.mp4]")
        assert len(cast.door.gate.asked) == 4  # draw, edit, speak and video asked; hearing did not
    assert dict(studio.calls)["draw"]["size"] == "1536x1024" and dict(studio.calls)["speak"]["instructions"] == "warm"
    assert dict(studio.calls)["film"] == {"model": "sora-2", "prompt": "waves", "seconds": "8", "size": "720x1280"}


async def test_documents_are_real_files_a_pdf_a_deck_and_a_spreadsheet(bare):
    (bare.workspace / "images").mkdir(parents=True)
    (bare.workspace / "images/dot.png").write_bytes(DOT)
    async with casting(bare) as cast:
        ok, said = await cast("documents.pdf", title="March", text="## Spend\n\n| item | cost |\n|---|---|\n| tea | 4 |\n\n<script>alert(1)</script>\n\n![dot](images/dot.png)",
                              path="reports/march.pdf")
        assert (ok, said) == (True, "Made the PDF [file: reports/march.pdf]")
        assert (bare.workspace / "reports/march.pdf").read_bytes().startswith(b"%PDF")

        slides = "# The plan\nFor Krishna\n---\n# Why\n- it is quick\n  - and cheap\nNotes: say it slowly\n---\n# Look\n![dot](images/dot.png)"
        assert await cast("documents.deck", slides=slides, path="decks/plan") == (True, "Made a deck of 3 slides [file: decks/plan.pptx]")
        deck = Presentation(bare.workspace / "decks/plan.pptx")
        assert [slide.shapes.title.text for slide in deck.slides] == ["The plan", "Why", "Look"]
        assert deck.slides[1].notes_slide.notes_text_frame.text == "say it slowly"
        assert any(shape.shape_type == 13 for shape in deck.slides[2].shapes)  # the picture

        tables = "item,cost\ntea,4\ncake,6.5\ntotal,=SUM(B2:B3)\n## People\nname\nAna"
        assert await cast("documents.sheet", tables=tables, path="sheets/spend.xlsx") == (
            True, "Made a spreadsheet with Sheet1 (4 rows), People (2 rows) [file: sheets/spend.xlsx]")
        book = load_workbook(bare.workspace / "sheets/spend.xlsx")
        assert book["Sheet1"]["B3"].value == 6.5 and book["Sheet1"]["B4"].value == "=SUM(B2:B3)" and book["Sheet1"]["A1"].font.bold


async def test_a_space_is_one_page_with_its_pictures_inside(bare):
    (bare.workspace / "images").mkdir(parents=True)
    (bare.workspace / "images/dot.png").write_bytes(DOT)
    async with casting(bare) as cast:
        assert await cast("documents.space", name="tips", html='<img src="images/dot.png"><img src="https://x.example/a.png">') == (True, "Made the space tips. [space: tips]")
        assert await cast("documents.space", name="tips", html="<p>again</p>") == (True, "Remade the space tips. [space: tips]")
        assert (await cast("documents.space", name="../out", html="x"))[0] is False
    async with casting(bare) as cast:
        await cast("documents.space", name="pics", html='<img src="images/dot.png"><img src="https://x.example/a.png">')
    page = (bare.workspace / "spaces/pics/index.html").read_text()
    assert 'src="data:image/png;base64,' in page and 'src="https://x.example/a.png"' in page


async def test_widgets_show_in_the_chat_and_are_kept_there(bare):
    chat = bare.chats.new()["id"]
    (bare.workspace / "images").mkdir(parents=True)
    (bare.workspace / "images/dot.png").write_bytes(DOT)
    async with casting(bare) as cast:
        async with cast.door.turn(chat=chat):
            assert await cast("show.card", title="Septime", text="Table for two at **20:00**", picture="images/dot.png", url="https://septime-charonne.fr") == (
                True, "Shown in the chat: a card (Septime).")
            assert await cast("show.map", place="48.8534, 2.3803", label="Septime") == (True, "Shown in the chat: a map of 48.8534, 2.3803 (48.85340, 2.38030).")
            assert await cast("show.options", prompt="Shall I book?", options="Book it|Not now") == (True, "Shown in the chat: reply buttons (Shall I book?).")
            assert (await cast("show.card", title="x", text="y", picture="", url="javascript:alert(1)"))[1] == "Not done: javascript:alert(1) is not a web address"
    shown = [event for event in bare.chats.read(chat) if event["type"] == "shown"]
    assert [event["kind"] for event in shown] == ["card", "map", "options"]
    assert shown[1]["lat"] == 48.8534 and shown[2]["options"] == ["Book it", "Not now"]
    assert not cast.door.gate.asked  # showing asks nothing


async def test_handing_over_the_browser_holds_gandalfs_hands_until_it_comes_back(bare, site):
    async with casting(bare) as cast:
        assert (await cast("browser.open", url=site))[0]
        session = cast.kit.sessions["browser"]

        async def meanwhile(why, url):
            assert session.held
            assert await cast("browser.read") == (False, "Not done: the user has taken over the browser; wait until they hand it back")
            return True

        cast.door.gate.hand_over = meanwhile
        ok, said = await cast("browser.hand_over", why="sign in to your bookshelf")
        assert ok and said.startswith("The user handed the browser back. It is on")
        assert not session.held and (await cast("browser.read"))[0]
        async with cast.door.turn(away=True):
            assert (await cast("browser.hand_over", why="x"))[1].startswith("Not done: the user could not take the browser")
