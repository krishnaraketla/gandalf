from datetime import date, timedelta
import json
import threading
import time

import httpx
import pytest
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from conftest import runes, wire, writes
from tests.fixture.bookshelf.account import READER
from tests.fixture.mailbox.desk import CLIENT, build as desk
from tests.fixture.serving import serving
from gandalf.agent.gandalf import Gandalf
from gandalf.agent.moves import React, Reply
from gandalf.agent.talk import own
from gandalf.customers import Customers
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.mind import Message
from gandalf.minds.scripted import ScriptedMind
from gandalf.mithril.outside import Pinned, Thread
from gandalf.spellbook import Fire, Spell
from gandalf.web.app import build

HERE = "http://127.0.0.1"
MOVES = [{"cast": "bookshelf.add_to_shelf", "inputs": {"book": "/book/1", "shelf": "read"}}, {"say": "Finished."}]
SIGN_IN = [{"cast": "bookshelf.sign_in", "inputs": {"username": "reader"}}, {"say": "Signed in."}]
chat_moves = MOVES
shown = {}  # the last card each page was shown, by the page


def heard(socket, ids: bool = False) -> dict:
    """The next event. A chat's new name comes on its own, once its first turn is over, so it is skipped here.
    An answer's and a card's ids are new each time, so they are left out unless ids is True."""
    while (event := socket.receive_json())["type"] == "retitled":
        pass
    if "card" in event:
        shown[id(socket)] = event["card"]
    if not ids:
        event.pop("card", None)
        if event["type"] == "say":
            event.pop("id", None)
    return event


def approve(socket, yes: bool = True, card: str | None = None) -> None:
    """Answers the last card this page was shown, as its buttons would."""
    socket.send_json({"approved": yes, "card": card or shown.get(id(socket), "")})


def say(socket, text: str, chat: str = "") -> str:
    """Says something as the page would; a new chat is started when none is given. Returns its id."""
    socket.send_json({"text": text, "chat": chat})
    if not chat:
        made = heard(socket)
        assert made["type"] == "chat" and made["title"] == "New chat"  # a model names it after the first answer
        chat = made["id"]
    sent = heard(socket)
    assert sent["type"] == "user" and heard(socket) == {"type": "read", "of": sent["id"]}  # Gandalf took it in
    return chat


async def named(first: str) -> str:
    """Stands in for the model that names a chat. A first message that says 'unnamed' gets no name."""
    if "unnamed" in first:
        raise RuntimeError("the model gave no name")
    return "Named by the model"


def named_as(chat, kept: str, title: str) -> None:
    """The model names a new chat a moment after its first message, so a test waits for the name to land."""
    for _ in range(100):
        if next(c["title"] for c in chat.get("/chats").json() if c["id"] == kept) == title:
            return
        time.sleep(0.02)
    raise AssertionError(f"the chat was not named {title!r}")


@pytest.fixture
def chat(home):
    """Opens the chat as the page would, with a scripted mind behind it."""
    site = build(home, lambda: ScriptedMind(*map(wire, chat_moves)), titler=named)
    with TestClient(site, base_url=HERE) as client:
        client.home = home
        client.chat = lambda origin=HERE: client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": origin})
        yield client


@pytest.mark.parametrize("approved, outcome", [(True, ["shelf 1"]), (False, [])])
def test_a_write_shows_an_approval_card_and_waits_for_the_click(chat, site, approved, outcome):
    with chat.chat() as socket:
        say(socket, "Mark Dune as read")
        assert heard(socket)["type"] == "cast"
        card = heard(socket)
        assert card["type"] == "approval" and "add_to_shelf" in card["text"] and "shelf: read" in card["text"]
        assert writes(site) == []  # nothing happens until the user answers
        approve(socket, approved)
        assert heard(socket)["ok"] is approved
        assert heard(socket) == {"type": "say", "text": "Finished."}
    assert writes(site) == outcome
    assert [entry["event"] for entry in chat.get("/record").json()][-2:] == ["rune_cast", "casting"]


def test_closing_the_chat_refuses_a_waiting_write(chat, site):
    with chat.chat() as socket:
        say(socket, "Mark Dune as read")
        assert [heard(socket)["type"] for _ in range(2)] == ["cast", "approval"]
    assert writes(site) == []


def test_the_user_can_stop_a_turn_and_nothing_more_is_cast(chat, site):
    with chat.chat() as socket:
        kept = say(socket, "Mark Dune as read")
        assert [heard(socket)["type"] for _ in range(2)] == ["cast", "approval"]
        socket.send_json({"stop": True})
        assert heard(socket) == {"type": "stopped"}
        assert [e["type"] for e in chat.home.chats.read(kept) if e["type"] != "title"][-1] == "stopped"  # kept, so the chat says so when shown again
        approve(socket)  # an answer to a stopped turn's card changes nothing
        say(socket, "Never mind", kept)
        assert heard(socket) == {"type": "say", "text": "Finished."}
    assert writes(site) == []


def test_only_the_page_that_asked_is_shown_the_card_and_may_answer_it(chat, site):
    with chat.chat() as asker, chat.chat() as later:  # a second page, opened after the first
        say(asker, "Mark Dune as read")
        assert [heard(asker)["type"] for _ in range(2)] == ["cast", "approval"]
        approve(later, card=shown[id(asker)])
        time.sleep(0.3)
        assert writes(site) == []  # the other page's yes counts for nothing, even naming the card
        approve(asker, False)
        assert asker.receive_json()["ok"] is False
    assert writes(site) == []


def test_a_late_answer_to_one_card_cannot_answer_the_next(chat, site, monkeypatch):
    second = {"cast": "bookshelf.add_to_shelf", "inputs": {"book": "/book/2", "shelf": "read"}}
    monkeypatch.setitem(globals(), "chat_moves", [MOVES[0], second, {"say": "Finished."}])
    with chat.chat() as socket:
        say(socket, "Mark both as read")
        assert [heard(socket)["type"] for _ in range(2)] == ["cast", "approval"]
        first = shown[id(socket)]
        approve(socket)
        assert [heard(socket)["type"] for _ in range(3)] == ["result", "cast", "approval"]
        approve(socket, card=first)                          # a second click on the first card, arriving late
        socket.send_json({"approved": True})                 # or a yes that names no card
        time.sleep(0.3)
        assert writes(site) == ["shelf 1"]
        approve(socket, False)
        assert heard(socket)["ok"] is False
    assert writes(site) == ["shelf 1"]


def test_only_gandalfs_own_page_may_open_the_chat(chat):
    with pytest.raises(WebSocketDisconnect), chat.chat(origin="http://evil.example"):
        pass
    assert TestClient(chat.app, base_url="http://evil.example").get("/").status_code == 400
    assert "Gandalf" in chat.get("/").text and chat.get("/static/chat.js").status_code == 200
    assert "interactive-widget=resizes-visual" in chat.get("/").text and chat.get("/static/keyboard.js").status_code == 200
    assert 'key.key === "Enter" && !key.shiftKey && !key.isComposing && !TOUCH.matches' in chat.get("/static/composer.js").text


def test_a_secret_is_typed_at_the_keyhole_and_never_passes_through_the_chat(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", SIGN_IN)
    with chat.chat() as socket:
        say(socket, "Sign me in as reader")
        assert heard(socket)["type"] == "cast"
        assert heard(socket)["type"] == "approval"  # signing in is a write, so it asks first
        approve(socket)
        card = heard(socket)
        assert card == {"type": "keyhole", "app": "bookshelf", "name": "password", "text": "The reader's bookshelf password"}
        own = {"origin": HERE}
        wrong = {"app": "bank", "name": "pin", "secret": "x"}
        assert chat.post("/keyhole", json=wrong, headers=own).status_code == 403          # only the secret asked for
        assert chat.post("/keyhole", json={**card, "secret": READER["password"]}).status_code == 403  # only our page
        assert chat.post("/keyhole", json={**card, "secret": READER["password"]}, headers=own).json() == {"ok": True}
        result = heard(socket)
        assert result["ok"] and READER["password"] not in json.dumps(result)
        assert heard(socket) == {"type": "say", "text": "Signed in."}
    assert READER["password"] not in json.dumps(chat.get("/record").json())


def test_the_live_view_is_a_picture_of_the_apps_browser(chat):
    picture = chat.get("/view/bookshelf")
    assert picture.headers["content-type"] == "image/jpeg" and picture.content[:2] == b"\xff\xd8"
    assert chat.get("/view/bank").status_code == 404


def test_slash_name_casts_a_saved_spell(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", [{"say": "Dune is rated 4.3."}])
    chat.home.spellbook.save(Spell(name="dune_rating", words="Tell me how Dune is rated."))
    with chat.chat() as socket:
        say(socket, "/dune_rating")
        assert heard(socket) == {"type": "say", "text": "Dune is rated 4.3."}
        say(socket, "/no_such_spell")
        assert heard(socket)["type"] == "error"
    casting = chat.home.record.entries("casting")[0]
    assert casting["spell_name"] == "dune_rating" and casting["request"] == "Tell me how Dune is rated."


def test_the_web_app_does_not_light_signal_fires_the_scheduler_does(home, site):
    home.spellbook.save(Spell(name="shelve_dune", words="Put Dune on my read shelf."))
    home.spellbook.save(Fire(name="hourly", when="every 1h", spell="shelve_dune"))
    with TestClient(build(home, lambda: ScriptedMind(*map(wire, MOVES))), base_url=HERE):
        time.sleep(0.2)  # long enough for a loop inside the app to have lit it
    assert home.record.entries("signal_fire") == [] and writes(site) == []


def test_the_sign_in_card_takes_the_details_and_comes_back_to_be_edited_when_they_are_wrong(chat, monkeypatch):
    with serving(lambda base: desk(base, registers=False)) as address:
        connect = {"cast": "mithril.connect", "inputs": {"name": "mail", "found": f"{address}/mcp"}}
        monkeypatch.setitem(globals(), "chat_moves", [connect, {"say": "Connected."}])
        own, wrong = {"origin": HERE}, {**CLIENT, "client_secret": "mistyped"}
        with chat.chat() as socket:
            say(socket, "Connect my mail")
            assert [heard(socket)["type"] for _ in range(2)] == ["cast", "approval"]
            approve(socket)
            card = heard(socket)
            assert (card["type"], card["app"], list(card["fields"]), card["problem"]) == ("signin", "mail", ["client_id", "client_secret"], "")
            assert chat.post("/signin", json={"app": "mail", "values": CLIENT}).status_code == 403  # only our page
            chat.post("/signin", json={"app": "mail", "values": wrong}, headers=own)
            assert "Signed in" in httpx.get(heard(socket)["url"], follow_redirects=True).text  # the user's browser
            again = heard(socket)
            assert again["type"] == "signin" and "Check the client secret" in again["problem"]
            chat.post("/signin", json={"app": "mail", "values": CLIENT}, headers=own)  # edited, and sent again
            httpx.get(heard(socket)["url"], follow_redirects=True)
            assert [heard(socket)["type"] for _ in range(2)] == ["signed", "approval"]
            approve(socket)
            assert heard(socket) == {"type": "result", "ok": True, "text": "Done. mail is connected with 5 tools."}
        assert CLIENT["client_secret"] not in json.dumps(chat.get("/record").json())
        assert "mistyped" not in json.dumps(chat.get("/record").json())


def test_each_customer_has_a_seat_of_their_own_and_the_door_is_shut_without_a_key(chat, monkeypatch):
    """Ana's spell and Record are hers. Nobody else's key, and no key at all, reaches them."""
    monkeypatch.setitem(globals(), "chat_moves", [{"say": "Hello."}])
    people = Customers(chat.home)
    keys = {name: people.key(name) for name in ("ana", "ben")}
    people.home("ana").spellbook.save(Spell(name="hers", words="Say hello."))

    def enter(key):
        chat.cookies.clear()
        assert chat.post("/enter", json={"key": key}, headers={"origin": HERE}).json() == {"ok": True}
        return chat.get("/me").json().get("name")

    assert "personal link" in chat.get("/").text and chat.get("/record").status_code == 403  # no key
    with pytest.raises(WebSocketDisconnect):
        chat.chat().__enter__()
    assert enter("not a key") is None
    assert chat.post("/enter", json={"key": keys["ana"]}).json() == {"ok": False}  # another site's page
    assert enter(keys["ben"]) == "ben"
    with chat.chat() as socket:
        say(socket, "/hers")
        assert heard(socket)["type"] == "error"  # Ben has no such spell
    assert enter(keys["ana"]) == "ana"
    with chat.chat() as socket:
        say(socket, "/hers")
        assert heard(socket) == {"type": "say", "text": "Hello."}
    assert [entry["spell_name"] for entry in chat.get("/record").json()] == ["hers"]
    assert enter(keys["ben"]) == "ben" and chat.get("/record").json() == []
    assert chat.home.record.entries() == []  # nor did it reach the owner's Record
    assert enter(people.key("ana")) == "ana" and enter(keys["ana"]) is None  # a fresh link ends the old one


async def test_a_chat_is_kept_and_gandalf_remembers_it_after_a_restart(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", [{"say": "Noted."}])
    with chat.chat() as socket:
        kept = say(socket, "My cat is called Mog")
        assert heard(socket) == {"type": "say", "text": "Noted."}
        other = say(socket, "Something else")
        heard(socket)
    assert [c["id"] for c in chat.get("/chats").json()] == [other, kept]  # newest first
    named_as(chat, kept, "Named by the model")
    events = chat.get(f"/chats/{kept}").json()
    assert [(e["type"], e["text"]) for e in events if e["type"] not in ("read", "title")] == [
        ("user", "My cat is called Mog"), ("say", "Noted.")]
    assert [e["text"] for e in events if e["type"] == "title"] == ["New chat", "Named by the model"]
    assert chat.get("/chats/000000000000").status_code == 404 and chat.get("/chats/..%2Fx").status_code == 404
    mind = ScriptedMind(wire({"say": "Mog."}))  # as after a restart: a new mind, the chat read back
    gandalf = Gandalf(mind, {}, chat.home, Doorkeeper(FixedGate(False)), chat.home.chats.read(kept))
    assert [event async for event in gandalf.hear("What is my cat called?")][-1]["text"] == "Mog."
    assert gandalf.talk[:3] == [Message("user", "My cat is called Mog"), own({"say": "Noted."}), Message("user", "What is my cat called?")]
    assert "Something else" not in mind.asked[0]  # another chat is not this one's memory


def test_later_turns_of_one_chat_are_shown_the_same_seal(home):
    asked = []

    class Mind(ScriptedMind):
        async def ask(self, system, prompt, shape):
            asked.append(prompt[0].text.split("\n", 1)[0])
            return await super().ask(system, prompt, shape)

    site = build(home, lambda: Mind(wire({"say": "Noted."})), titler=named)
    with TestClient(site, base_url=HERE) as client:
        with client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
            kept = say(socket, "Hi")
            heard(socket)
            say(socket, "Again", kept)
            heard(socket)
            other = say(socket, "New chat")
            heard(socket)
    assert asked[0] == asked[1] == f"<harness-{home.chats.seal(kept)}>"
    assert asked[2] == f"<harness-{home.chats.seal(other)}>" and asked[2] != asked[0]


def test_a_scroll_written_in_a_chat_is_on_the_sheet_the_next_turn(home):
    sheets = []

    class Mind(ScriptedMind):
        async def ask(self, system, prompt, shape):
            sheets.append(prompt[0].text)
            return await super().ask(system, prompt, shape)

    site = build(home, lambda: Mind(wire({"say": "Noted."})), titler=named)
    with TestClient(site, base_url=HERE) as client:
        with client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
            kept = say(socket, "Hi")
            heard(socket)
            home.chronicle.write("Roses go in the south bed", "garden")
            say(socket, "Again", kept)
            heard(socket)
    assert "Roses go in the south bed" not in sheets[0]
    assert "Scroll garden:" in sheets[1] and "Roses go in the south bed" in sheets[1]


def test_the_page_lists_the_fires_and_one_can_be_put_out(chat):
    chat.home.spellbook.save(Fire(name="flowers", when="2099-12-15 17:00", remind="Buy flowers"))
    chat.home.spellbook.save(Fire(name="hourly", when="every 1h", health="bookshelf"))
    listed = {fire["name"]: fire for fire in chat.get("/fires").json()}
    assert listed["flowers"]["does"] == "reminds you: Buy flowers" and listed["flowers"]["once"] is True
    assert listed["flowers"]["next"].startswith("2099-12-15T17:00") and listed["flowers"]["last"] is None
    own = {"origin": HERE}
    assert chat.post("/fires/flowers/out", headers={"origin": "http://evil.example"}).status_code == 404  # only our page
    assert chat.post("/fires/flowers/out", headers=own).json() == {"ok": True}
    assert chat.post("/fires/nothing/out", headers=own).status_code == 404
    assert [fire.name for fire in chat.home.spellbook.fires()] == ["hourly"]
    assert chat.home.record.entries("spellbook")[-1]["by"] == "fires page"


def test_the_page_lists_the_mithril_threads(chat):
    assert chat.get("/threads").json()["apps"] == []
    chat.home.threads.save(Thread(name="learn", url="https://learn.example/mcp",
                                  tools={"search": Pinned(reads=True, mark="a"), "send": Pinned(reads=False, mark="b")}))
    chat.home.record.note("thread_admitted", app="learn", where="https://learn.example/mcp", tools=["search", "send"])
    listed = chat.get("/threads").json()
    [learn] = listed["apps"]
    assert learn["where"] == "https://learn.example/mcp" and learn["since"] and not learn["program"]
    assert learn["tools"] == [{"name": "search", "reads": True}, {"name": "send", "reads": False}]
    assert "read" in {thread["name"]: thread["runes"] for thread in listed["native"]}["files"]


def test_suggested_connections_are_always_offered(chat):
    names = [item["name"] for item in chat.get("/threads").json()["suggested"]]
    assert "gmail" in names and "notion" in names
    chat.home.threads.save(Thread(name="gmail", url="https://gmail.example/mcp", tools={}))
    assert "gmail" in [item["name"] for item in chat.get("/threads").json()["suggested"]]  # always offered, even connected
    chat.home.strongbox.put("outlook", "sign_in", "{}")
    assert "outlook" in [item["name"] for item in chat.get("/threads").json()["suggested"]]


def test_a_chat_can_be_renamed(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", [{"say": "Noted."}])
    with chat.chat() as socket:
        kept = say(socket, "First words")
        heard(socket)
    own = {"origin": HERE}
    named_as(chat, kept, "Named by the model")  # the model's name lands first, so the rename is the last word
    assert chat.post(f"/chats/{kept}/title", json={"title": "  Garden   plans "}, headers=own).json() == {"ok": True}
    assert chat.post("/chats/000000000000/title", json={"title": "x"}, headers=own).status_code == 404
    assert chat.get("/chats").json()[0]["title"] == "Garden plans"


def test_a_thread_can_be_cut_from_the_page(chat):
    chat.home.threads.save(Thread(name="learn", url="https://learn.example/mcp"))
    assert chat.post("/threads/learn/cut", headers={"origin": "http://evil.example"}).status_code == 404  # only our page
    assert chat.post("/threads/nothing/cut", headers={"origin": HERE}).status_code == 404
    assert chat.post("/threads/learn/cut", headers={"origin": HERE}).json() == {"ok": True}
    assert chat.home.threads.all() == [] and chat.home.record.entries("thread_cut")[-1]["app"] == "learn"


def test_a_chat_is_unread_until_the_user_looks_at_it(chat):
    chats = chat.home.chats
    made = chats.new()
    chats.add(made["id"], {"type": "user", "text": "Hi"})
    assert [c["unread"] for c in chats.all() if c["id"] == made["id"]] == [False]  # the user's own words are not unread
    chats.add(made["id"], {"type": "say", "text": "Hello"})
    assert [c["unread"] for c in chat.get("/chats").json() if c["id"] == made["id"]] == [True]
    assert chat.post(f"/chats/{made['id']}/seen", headers={"origin": HERE}).json() == {"ok": True}
    assert [c["unread"] for c in chats.all() if c["id"] == made["id"]] == [False]
    chats.add(made["id"], {"type": "fire", "name": "later", "text": "Reminder"})
    assert [c["unread"] for c in chats.all() if c["id"] == made["id"]] == [True]


def test_a_chat_kept_before_unread_was_recorded_is_not_unread(chat):
    chat.home.chats.add("0123456789ab", {"type": "title", "text": "Old"})
    chat.home.chats.add("0123456789ab", {"type": "user", "text": "Old"})
    chat.home.chats.add("0123456789ab", {"type": "say", "text": "Old answer"})
    assert [c["unread"] for c in chat.home.chats.all() if c["id"] == "0123456789ab"] == [False]


def test_a_reaction_is_one_move_and_does_not_end_the_turn():
    assert Reply.model_validate_json('{"move": {"react": "👍"}}').move == React(react="👍")
    with pytest.raises(ValueError):
        Reply.model_validate_json('{"move": {"react": "👍", "say": "Ok"}}')


def test_a_browser_screenshot_is_served_only_by_its_name(chat):
    shots = chat.home.root / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    (shots / "20261215-120611-760133.jpg").write_bytes(b"\xff\xd8jpeg")
    assert chat.get("/shots/20261215-120611-760133.jpg").content == b"\xff\xd8jpeg"
    assert chat.get("/shots/..%2F..%2Fsecret.jpg").status_code == 404
    assert chat.get("/shots/20261215-120611-760134.jpg").status_code == 404


def test_a_chat_can_be_found_by_what_was_said_and_deleted(chat):
    chats = chat.home.chats
    made, other = chats.new(), chats.new()
    chats.add(made["id"], {"type": "say", "text": "Plant the tulips in March, the roses in May."})
    own = {"origin": HERE}
    [found] = chat.post("/search", json={"words": "TULIPS"}, headers=own).json()
    assert found["id"] == made["id"] and "tulips in March" in found["said"]
    assert chat.post("/search", json={"words": "t"}, headers=own).json() == []  # one letter finds nothing
    assert chat.post(f"/chats/{made['id']}/delete", headers={"origin": "http://evil.example"}).status_code == 404  # only our page
    assert chat.post(f"/chats/{made['id']}/delete", headers=own).json() == {"ok": True}
    assert [c["id"] for c in chat.get("/chats").json()] == [other["id"]]
    assert chat.home.record.entries("chat_deleted")[-1]["chat"] == made["id"]


def test_the_page_shows_the_spells_and_the_chronicle_and_a_note_can_be_forgotten(chat):
    chat.home.spellbook.save(Spell(name="morning", words="Summarize my unread mail"))
    assert chat.get("/spells").json() == [{"name": "morning", "words": "Summarize my unread mail", "fires": []}]
    chat.home.chronicle.write("Likes tulips")
    chat.home.chronicle.write("Roses go in the south bed", "garden")
    listed = {scroll["name"]: scroll for scroll in chat.get("/chronicle").json()}
    user, garden = listed["user"], listed["garden"]
    assert user["notes"][0].endswith(": Likes tulips") and listed["today"]["notes"] == []  # the standard scrolls are listed too
    own, note = {"origin": HERE}, {"note": user["notes"][0]}
    assert chat.post("/chronicle/user/forget", json=note, headers={"origin": "http://evil.example"}).status_code == 404  # only our page
    assert chat.post("/chronicle/nothing/forget", json=note, headers=own).status_code == 404
    assert chat.post("/chronicle/user/forget", json=note, headers=own).json() == {"ok": True}
    after = {scroll["name"]: scroll["notes"] for scroll in chat.get("/chronicle").json()}
    assert after["user"] == [] and after["garden"] == garden["notes"]
    assert chat.home.record.entries("forgotten")[-1]["scroll"] == "user"


def test_a_spell_can_be_written_on_the_page_and_deleted_once_no_fire_casts_it(chat):
    own, theirs = {"origin": HERE}, {"origin": "http://evil.example"}
    assert chat.post("/spells", json={"name": "morning", "words": "Summarize my mail"}, headers=theirs).status_code == 403
    assert chat.post("/spells", json={"name": "Bad Name", "words": "x"}, headers=own).status_code == 422
    assert chat.post("/spells", json={"name": "morning", "words": "  "}, headers=own).status_code == 422
    assert chat.post("/spells", json={"name": "morning", "words": "Summarize my mail"}, headers=own).json() == {"ok": True}
    assert chat.home.spellbook.spells()["morning"].words == "Summarize my mail"
    assert chat.post("/spells", json={"name": "morning", "words": "Something else"}, headers=own).status_code == 409
    chat.home.spellbook.save(Fire(name="morning_mail", when="08:00", spell="morning"))
    assert chat.get("/spells").json() == [{"name": "morning", "words": "Summarize my mail", "fires": ["morning_mail"]}]
    refused = chat.post("/spells/morning/delete", headers=own)
    assert refused.status_code == 409 and "morning_mail" in refused.json()["error"]  # a fire would find nothing to cast
    chat.home.spellbook.forget(Fire, "morning_mail")
    assert chat.post("/spells/morning/delete", headers=theirs).status_code == 403
    assert chat.post("/spells/nothing/delete", headers=own).status_code == 404
    assert chat.post("/spells/morning/delete", headers=own).json() == {"ok": True}
    assert chat.home.spellbook.spells() == {}
    assert chat.home.record.entries("spellbook")[-1]["asked"] == "Delete this spell?\n  /morning"
    assert chat.home.record.entries("spellbook")[-2]["asked"] == "Save this spell?\n  /morning: Summarize my mail"


def test_gandalf_is_an_orb_drawn_from_its_own_pictures(chat):
    page = chat.get("/").text
    assert '<gandalf-orb id="mood"' in page and '@import "css/orb.css"' in chat.get("/static/style.css").text
    assert 'customElements.define("gandalf-orb"' in chat.get("/static/orb.js").text
    for name in ["fire.webp", "glass.webp", "lens.png", "flow.png", "swell.png"]:
        reply = chat.get(f"/static/orb/{name}")
        assert reply.status_code == 200 and reply.headers["content-type"].startswith("image/"), name


def test_the_tab_and_the_home_screen_are_named_gandalf_and_show_the_avatar(chat):
    page = chat.get("/").text
    assert "<title>Gandalf</title>" in page and 'apple-mobile-web-app-title" content="Gandalf"' in page
    assert 'rel="apple-touch-icon"' in page and "/static/apple-touch-icon.png" in page
    for path in ["/static/apple-touch-icon.png", "/apple-touch-icon.png", "/apple-touch-icon-precomposed.png"]:
        reply = chat.get(path)
        assert reply.status_code == 200 and reply.headers["content-type"] == "image/png", path
    assert chat.get("/static/manifest.json").json()["short_name"] == "Gandalf"
    assert chat.get("/static/manifest.json").json()["display"] == "standalone"
    assert 'apple-mobile-web-app-capable" content="yes"' in page
    assert chat.get("/sw.js").status_code == 200 and "showNotification" in chat.get("/sw.js").text


def test_the_page_can_ask_to_be_pushed_and_stop(chat):
    from gandalf.push import load, unb64
    from test_push import phone

    key = chat.get("/push").json()["key"]
    assert len(unb64(key)) == 65
    _, _, subscription = phone()
    own = {"origin": HERE}
    assert chat.post("/push", json=subscription, headers={"origin": "http://evil.example"}).status_code == 403
    assert chat.post("/push", json=subscription, headers=own).json() == {"ok": True}
    kept = load(chat.home.root)
    assert kept["to"][0]["endpoint"] == subscription["endpoint"]
    assert "subject" not in kept  # 127.0.0.1 is not a name Apple will take
    assert chat.post("/push", json={"endpoint": subscription["endpoint"], "off": True}, headers=own).json() == {"ok": True}
    assert load(chat.home.root)["to"] == []


def test_an_open_page_hears_a_fire_the_scheduler_lit(chat):
    from gandalf.push import told

    heard = []
    with chat.chat() as socket:
        reader = threading.Thread(target=lambda: heard.append(socket.receive_json()), daemon=True)
        reader.start()
        told(chat.home.root, {"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": ""})
        reader.join(2)
    assert heard == [{"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": ""}]


def test_the_strongbox_page_lists_names_and_never_a_value(chat):
    chat.home.strongbox.put("web", "tavily_key", "value-that-must-not-show")
    reply = chat.get("/strongbox")
    assert reply.status_code == 200 and reply.json() == [{"app": "web", "name": "tavily_key"}]
    assert "value-that-must-not-show" not in reply.text
    assert 'id="to-strongbox"' in chat.get("/").text and 'id="strongbox-view"' in chat.get("/").text


def test_a_key_is_changed_at_the_strongbox_keyhole_only_from_our_page_and_never_sent_back(chat):
    chat.home.strongbox.put("web", "tavily_key", "old-value")
    own = {"origin": HERE}
    assert chat.post("/strongbox/web/tavily_key", json={"secret": "new-value"}).status_code == 403   # only our page
    assert chat.post("/strongbox/web/other_key", json={"secret": "new-value"}, headers=own).status_code == 403  # only a key kept
    reply = chat.post("/strongbox/web/tavily_key", json={"secret": "new-value"}, headers=own)
    assert reply.json() == {"ok": True} and "new-value" not in reply.text
    assert chat.home.strongbox.get("web", "tavily_key") == "new-value"
    assert "new-value" not in chat.get("/strongbox").text


def test_a_new_chat_is_named_by_a_model_from_its_first_message_not_its_words(chat):
    with chat.chat() as socket:
        kept = say(socket, "Plan my garden for March")
    named_as(chat, kept, "Named by the model")
    assert [e["text"] for e in chat.get(f"/chats/{kept}").json() if e["type"] == "title"] == ["New chat", "Named by the model"]


def test_a_chat_the_model_cannot_name_stays_new_chat(chat):
    with chat.chat() as socket:
        kept = say(socket, "Keep this one unnamed")
    time.sleep(0.2)  # the naming has its chance to fail; the chat keeps its name and the turn is not failed
    assert [c["title"] for c in chat.get("/chats").json() if c["id"] == kept] == ["New chat"]


def test_a_calendar_file_is_looked_at_brought_in_and_taken_out(chat):
    home, own = chat.home, {"origin": HERE}
    file = b"BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:a\r\nDTSTART;VALUE=DATE:20260105\r\nSUMMARY:Dentist\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"
    assert chat.post("/horizon/import", content=file, headers={"origin": "http://evil.example"}).status_code == 403
    assert chat.post("/horizon/import?look", content=file, headers=own).json() == {"holds": "1 event, starting 2026-01-05.", "events": 1}
    assert home.horizon.events() == []  # only looked at
    assert chat.post("/horizon/import", content=file, headers=own).json()["new"] == 1 and home.horizon.events()[0].title == "Dentist"
    assert chat.post("/horizon/import", content=b"a,b", headers=own).status_code == 422
    taken = chat.get("/horizon/export")
    assert b"SUMMARY:Dentist" in taken.content and "horizon.ics" in taken.headers["content-disposition"]
    assert "Dentist" not in str(home.record.entries("horizon"))


def test_the_horizon_is_read_and_changed_from_its_page(chat):
    home, own, day = chat.home, {"origin": HERE}, str(date.today() + timedelta(days=1))
    days = f"/horizon?start={date.today()}&end={day}"
    home.spellbook.save(Fire(name="stretch", when="every 1h", remind="Stretch"))
    assert chat.post("/horizon", json={"title": "Dentist", "start": day}, headers={"origin": "http://evil.example"}).status_code == 403
    id = chat.post("/horizon", json={"title": "Dentist", "start": f"{day} 10:00", "id": "mine"}, headers=own).json()["id"]
    assert [(item["kind"], item["title"]) for item in chat.get(days).json()] == [("fire", "Stretch"), ("event", "Dentist")]
    wrong = chat.post(f"/horizon/{id}", json={"end": "09:00"}, headers=own)
    assert wrong.status_code == 422 and wrong.json()["error"] == "an event cannot end before it starts"
    assert chat.post("/horizon", json={"start": day}, headers=own).json()["error"] == "Give it a title."
    assert chat.post(f"/horizon/{id}", json={"where": "Main St"}, headers=own).json()["ok"] and home.horizon.get(id).where == "Main St"
    assert chat.post(f"/horizon/{id}/done", json={"day": day}, headers=own).json()["ok"] and home.horizon.get(id).done == [day]
    assert chat.post(f"/horizon/{id}/cancel", json={}, headers=own).json()["ok"] and home.horizon.events() == []
    assert chat.post(f"/horizon/{id}/cancel", json={}, headers=own).status_code == 422 and chat.get("/horizon").status_code == 422
    assert [entry["did"] for entry in home.record.entries("horizon")] == ["added", "changed", "done", "cancelled"]
    assert "Dentist" not in str(home.record.entries("horizon"))  # the Record never has the words


