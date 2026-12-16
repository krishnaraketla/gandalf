import sqlite3

import pytest
from starlette.testclient import TestClient

from gandalf.minds.scripted import ScriptedMind
from gandalf.web.app import build

HERE, OWN = "http://127.0.0.1", {"origin": "http://127.0.0.1"}
TRACE = "0af7651916cd43dd8448eb211c80319c"


@pytest.fixture
def page(home):
    with TestClient(build(home, lambda: ScriptedMind()), base_url=HERE) as client:
        client.home = home
        yield client


def scores(home) -> list[tuple]:
    with sqlite3.connect(home.root / "telemetry.db") as db:
        return db.execute("select trace, chat, score from scores").fetchall()


def test_a_thumb_is_kept_with_its_trace_and_in_its_chat_and_can_be_taken_back(page):
    chat = page.home.chats.new()["id"]
    assert page.post("/feedback", json={"chat": chat, "trace": TRACE, "score": 1}, headers=OWN).json() == {"ok": True}
    assert page.post("/feedback", json={"chat": chat, "trace": TRACE, "score": -1}, headers=OWN).json() == {"ok": True}
    assert scores(page.home) == [(TRACE, chat, -1)]  # one row per answer: the last thumb counts
    page.post("/feedback", json={"chat": chat, "trace": TRACE, "score": 0}, headers=OWN)
    assert scores(page.home) == []
    rated = [(e["trace"], e["score"]) for e in page.home.chats.read(chat) if e["type"] == "rated"]
    assert rated == [(TRACE, 1), (TRACE, -1), (TRACE, 0)]  # so the page shows the thumb again when the chat reopens


@pytest.mark.parametrize("change", [{"score": 2}, {"score": True}, {"score": "1"}, {"trace": "not hex"}, {"trace": "a" * 33},
                                    {"trace": None}, {"chat": "000000000000"}, {"chat": None}])
def test_a_bad_rating_is_refused(page, change):
    chat = page.home.chats.new()["id"]
    assert page.post("/feedback", json={"chat": chat, "trace": TRACE, "score": 1, **change}, headers=OWN).status_code == 400
    assert not (page.home.root / "telemetry.db").exists()


def test_only_gandalfs_own_page_may_rate(page):
    chat = page.home.chats.new()["id"]
    assert page.post("/feedback", json={"chat": chat, "trace": TRACE, "score": 1}, headers={"origin": "http://evil.example"}).status_code == 403
    assert not [e for e in page.home.chats.read(chat) if e["type"] == "rated"]
