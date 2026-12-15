import json
import time

import httpx
import pytest
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from conftest import runes, wire, writes
from fixture.bookshelf.account import READER
from fixture.mailbox.desk import CLIENT, build as desk
from fixture.serving import serving
from gandalf.agent.gandalf import Gandalf
from gandalf.agent.moves import React, Reply
from gandalf.customers import Customers
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.minds.scripted import ScriptedMind
from gandalf.mithril.outside import Pinned, Thread
from gandalf.spellbook import Fire, Spell
from gandalf.web.app import build

HERE = "http://127.0.0.1"
MOVES = [{"cast": "bookshelf.add_to_shelf", "inputs": {"book": "/book/1", "shelf": "read"}}, {"say": "Finished."}]
SIGN_IN = [{"cast": "bookshelf.sign_in", "inputs": {"username": "reader"}}, {"say": "Signed in."}]
chat_moves = MOVES


def say(socket, text: str, chat: str = "") -> str:
    """Says something as the page would; a new chat is started when none is given. Returns its id."""
    socket.send_json({"text": text, "chat": chat})
    if not chat:
        made = socket.receive_json()
        assert made["type"] == "chat" and made["title"] == text
        chat = made["id"]
    sent = socket.receive_json()
    assert sent["type"] == "user" and socket.receive_json() == {"type": "read", "of": sent["id"]}  # Gandalf took it in
    return chat


@pytest.fixture
def chat(home):
    """Opens the chat as the page would, with a scripted mind behind it."""
    site = build(home, lambda: ScriptedMind(*map(wire, chat_moves)), tick=0.05)
    with TestClient(site, base_url=HERE) as client:
        client.home = home
        client.chat = lambda origin=HERE: client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": origin})
        yield client


@pytest.mark.parametrize("approved, outcome", [(True, ["shelf 1"]), (False, [])])
def test_a_write_shows_an_approval_card_and_waits_for_the_click(chat, site, approved, outcome):
    with chat.chat() as socket:
        say(socket, "Mark Dune as read")
        assert socket.receive_json()["type"] == "cast"
        card = socket.receive_json()
        assert card["type"] == "approval" and "add_to_shelf" in card["text"] and "shelf: read" in card["text"]
        assert writes(site) == []  # nothing happens until the user answers
        socket.send_json({"approved": approved})
        assert socket.receive_json()["ok"] is approved
        assert socket.receive_json() == {"type": "say", "text": "Finished."}
    assert writes(site) == outcome
    assert [entry["event"] for entry in chat.get("/record").json()][-2:] == ["rune_cast", "casting"]


def test_closing_the_chat_refuses_a_waiting_write(chat, site):
    with chat.chat() as socket:
        say(socket, "Mark Dune as read")
        assert [socket.receive_json()["type"] for _ in range(2)] == ["cast", "approval"]
    assert writes(site) == []


def test_only_the_page_that_asked_is_shown_the_card_and_may_answer_it(chat, site):
    with chat.chat() as asker, chat.chat() as later:  # a second page, opened after the first
        say(asker, "Mark Dune as read")
        assert [asker.receive_json()["type"] for _ in range(2)] == ["cast", "approval"]
        later.send_json({"approved": True})
        time.sleep(0.3)
        assert writes(site) == []  # the other page's yes counts for nothing
        asker.send_json({"approved": False})
        assert asker.receive_json()["ok"] is False
    assert writes(site) == []


def test_only_gandalfs_own_page_may_open_the_chat(chat):
    with pytest.raises(WebSocketDisconnect), chat.chat(origin="http://evil.example"):
        pass
    assert TestClient(chat.app, base_url="http://evil.example").get("/").status_code == 400
    assert "Gandalf" in chat.get("/").text and chat.get("/static/chat.js").status_code == 200


def test_a_secret_is_typed_at_the_keyhole_and_never_passes_through_the_chat(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", SIGN_IN)
    with chat.chat() as socket:
        say(socket, "Sign me in as reader")
        assert socket.receive_json()["type"] == "cast"
        assert socket.receive_json()["type"] == "approval"  # signing in is a write, so it asks first
        socket.send_json({"approved": True})
        card = socket.receive_json()
        assert card == {"type": "keyhole", "app": "bookshelf", "name": "password", "text": "The reader's bookshelf password"}
        own = {"origin": HERE}
        wrong = {"app": "bank", "name": "pin", "secret": "x"}
        assert chat.post("/keyhole", json=wrong, headers=own).status_code == 403          # only the secret asked for
        assert chat.post("/keyhole", json={**card, "secret": READER["password"]}).status_code == 403  # only our page
        assert chat.post("/keyhole", json={**card, "secret": READER["password"]}, headers=own).json() == {"ok": True}
        result = socket.receive_json()
        assert result["ok"] and READER["password"] not in json.dumps(result)
        assert socket.receive_json() == {"type": "say", "text": "Signed in."}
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
        assert socket.receive_json() == {"type": "say", "text": "Dune is rated 4.3."}
        say(socket, "/no_such_spell")
        assert socket.receive_json()["type"] == "error"
    casting = chat.home.record.entries("casting")[0]
    assert casting["spell_name"] == "dune_rating" and casting["request"] == "Tell me how Dune is rated."


def test_a_signal_fire_burns_while_the_web_app_runs_and_tells_an_open_chat(home, site):
    home.spellbook.save(Spell(name="shelve_dune", words="Put Dune on my read shelf."))
    with TestClient(build(home, lambda: ScriptedMind(*map(wire, MOVES)), tick=0.05), base_url=HERE) as client:
        with client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
            home.spellbook.save(Fire(name="hourly", when="every 1h", spell="shelve_dune"))  # seen on the next tick
            assert socket.receive_json() == {"type": "fire", "name": "hourly", "text": "Finished.", "chat": ""}
    assert [entry["event"] for entry in home.record.entries()][-2:] == ["casting", "fire_out"]
    assert home.record.entries("approval")[0]["approved"] is False and writes(site) == []  # nobody was asked


def test_a_reminder_lit_while_no_chat_is_open_is_told_when_one_opens(home):
    with TestClient(build(home, lambda: ScriptedMind(), tick=0.05), base_url=HERE) as client:
        home.spellbook.save(Fire(name="flowers", when="2026-01-01 17:00", remind="Buy flowers"))
        while home.spellbook.fires():
            time.sleep(0.05)
        with client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
            assert socket.receive_json() == {"type": "fire", "name": "flowers", "text": "Buy flowers", "chat": ""}


def test_the_sign_in_card_takes_the_details_and_comes_back_to_be_edited_when_they_are_wrong(chat, monkeypatch):
    with serving(lambda base: desk(base, registers=False)) as address:
        connect = {"cast": "mithril.connect", "inputs": {"name": "mail", "found": f"{address}/mcp"}}
        monkeypatch.setitem(globals(), "chat_moves", [connect, {"say": "Connected."}])
        own, wrong = {"origin": HERE}, {**CLIENT, "client_secret": "mistyped"}
        with chat.chat() as socket:
            say(socket, "Connect my mail")
            assert [socket.receive_json()["type"] for _ in range(2)] == ["cast", "approval"]
            socket.send_json({"approved": True})
            card = socket.receive_json()
            assert (card["type"], card["app"], list(card["fields"]), card["problem"]) == ("signin", "mail", ["client_id", "client_secret"], "")
            assert chat.post("/signin", json={"app": "mail", "values": CLIENT}).status_code == 403  # only our page
            chat.post("/signin", json={"app": "mail", "values": wrong}, headers=own)
            assert "Signed in" in httpx.get(socket.receive_json()["url"], follow_redirects=True).text  # the user's browser
            again = socket.receive_json()
            assert again["type"] == "signin" and "Check the client secret" in again["problem"]
            chat.post("/signin", json={"app": "mail", "values": CLIENT}, headers=own)  # edited, and sent again
            httpx.get(socket.receive_json()["url"], follow_redirects=True)
            assert [socket.receive_json()["type"] for _ in range(2)] == ["signed", "approval"]
            socket.send_json({"approved": True})
            assert socket.receive_json() == {"type": "result", "ok": True, "text": "Done. mail is connected with 5 tools."}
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
        assert socket.receive_json()["type"] == "error"  # Ben has no such spell
    assert enter(keys["ana"]) == "ana"
    with chat.chat() as socket:
        say(socket, "/hers")
        assert socket.receive_json() == {"type": "say", "text": "Hello."}
    assert [entry["spell_name"] for entry in chat.get("/record").json()] == ["hers"]
    assert enter(keys["ben"]) == "ben" and chat.get("/record").json() == []
    assert chat.home.record.entries() == []  # nor did it reach the owner's Record
    assert enter(people.key("ana")) == "ana" and enter(keys["ana"]) is None  # a fresh link ends the old one


async def test_a_chat_is_kept_and_gandalf_remembers_it_after_a_restart(chat, monkeypatch):
    monkeypatch.setitem(globals(), "chat_moves", [{"say": "Noted."}])
    with chat.chat() as socket:
        kept = say(socket, "My cat is called Mog")
        assert socket.receive_json() == {"type": "say", "text": "Noted."}
        other = say(socket, "Something else")
        socket.receive_json()
    assert [c["id"] for c in chat.get("/chats").json()] == [other, kept]  # newest first
    assert [(e["type"], e["text"]) for e in chat.get(f"/chats/{kept}").json() if e["type"] != "read"] == [
        ("title", "My cat is called Mog"), ("user", "My cat is called Mog"), ("say", "Noted.")]
    assert chat.get("/chats/000000000000").status_code == 404 and chat.get("/chats/..%2Fx").status_code == 404
    mind = ScriptedMind(wire({"say": "Mog."}))  # as after a restart: a new mind, the chat read back
    gandalf = Gandalf(mind, {}, chat.home, Doorkeeper(FixedGate(False)), chat.home.chats.read(kept))
    assert [event async for event in gandalf.hear("What is my cat called?")][-1]["text"] == "Mog."
    assert "User: My cat is called Mog\nGandalf: Noted.\nUser: What is my cat called?" in mind.asked[0]
    assert "Something else" not in mind.asked[0]  # another chat is not this one's memory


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
        socket.receive_json()
    own = {"origin": HERE}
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
    made = chats.new("Hi")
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
