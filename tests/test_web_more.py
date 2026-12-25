"""The chat page's newer parts: reactions to Gandalf's answers, the files and spaces he makes, and taking his browser over."""

import pytest
from starlette.testclient import TestClient

from conftest import wire
from test_web import heard, named, say
from gandalf.home import Home
from gandalf.minds.scripted import ScriptedMind
from gandalf.strongbox import MemoryStrongbox
from gandalf.web.app import build

HERE = "http://127.0.0.1"


@pytest.fixture
def page(tmp_path):
    """The chat page for a home with nothing taught, whose Gandalf answers once."""
    home = Home(tmp_path, MemoryStrongbox())
    with TestClient(build(home, lambda: ScriptedMind(wire({"say": "Here it is."})), titler=named), base_url=HERE) as client:
        client.home = home
        client.chat = lambda: client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE})
        yield client


def test_the_user_reacts_to_an_answer_and_gandalf_sees_it_next_time(page):
    with page.chat() as socket:
        chat = say(socket, "Find me a cafe")
        answer = heard(socket, ids=True)
        assert answer["type"] == "say" and len(answer["id"]) == 8
        socket.send_json({"react": "❤️", "to": answer["id"], "chat": chat})
        socket.send_json({"react": "🍕", "to": answer["id"], "chat": chat})       # not one of the reactions
        socket.send_json({"react": "👍", "to": "not-an-answer", "chat": chat})  # no such answer
        socket.send_json({"react": "", "to": answer["id"], "chat": chat})        # taken back
    kept = [event for event in page.home.chats.read(chat) if event["type"] == "reacted"]
    assert [event["emoji"] for event in kept] == ["❤️", ""] and kept[0]["of"] == answer["id"]

    from gandalf.agent.gandalf import Gandalf
    seen = Gandalf(None, {}, page.home, None, page.home.chats.read(chat)).talk
    assert [message.text for message in seen[-2:]] == ["The user reacted ❤️ to Gandalf's answer", "The user took back their reaction"]
    assert {message.source for message in seen[-2:]} == {"harness"}  # told by the harness, not said by the user


def test_made_files_are_served_from_the_workspace_and_cannot_run(page):
    (page.home.workspace / "images").mkdir(parents=True)
    (page.home.workspace / "images" / "fox.png").write_bytes(b"\x89PNG")
    (page.home.workspace / "evil.html").write_text("<script>alert(1)</script>")
    (page.home.workspace / ".venv").mkdir()
    (page.home.workspace / ".venv" / "secret.txt").write_text("hidden")
    shown = page.get("/workspace/images/fox.png")
    assert shown.status_code == 200 and shown.content == b"\x89PNG" and shown.headers["content-security-policy"].startswith("sandbox;")
    assert page.get("/workspace/images/fox.png?download").headers["content-disposition"].startswith("attachment")
    assert "sandbox" in page.get("/workspace/evil.html").headers["content-security-policy"]
    for hidden in ("/workspace/.venv/secret.txt", "/workspace/../record.jsonl", "/workspace/%2e%2e/record.jsonl", "/workspace/nothing.txt"):
        assert page.get(hidden).status_code == 404, hidden


def test_a_space_runs_in_a_sandbox_with_no_site_of_its_own(page):
    (page.home.workspace / "spaces" / "tips").mkdir(parents=True)
    (page.home.workspace / "spaces" / "tips" / "index.html").write_text("<p>tips</p>")
    (page.home.workspace / "spaces" / "empty").mkdir()
    (page.home.workspace / "spaces" / "Nope").mkdir()
    served = page.get("/spaces/tips/")
    assert served.status_code == 200 and served.text == "<p>tips</p>"
    policy = served.headers["content-security-policy"]
    assert policy.startswith("sandbox allow-scripts") and "allow-same-origin" not in policy  # no origin: no cookie, no reaching Gandalf
    assert page.get("/spaces/nope/").status_code == 404 and page.get("/spaces/Tips/").status_code == 404
    assert page.get("/spaces").json() == ["tips"]
    assert 'id="spaces"' in page.get("/").text and 'id="space-view"' in page.get("/").text


def test_the_browser_is_driven_from_the_live_view_only_once_taken_over(page):
    assert page.post("/view/browser/act", json={"do": "take"}, headers={"origin": HERE}).status_code == 403  # no browser is open yet


def test_gandalf_hands_the_browser_over_and_waits_until_it_comes_back(tmp_path, site):
    home = Home(tmp_path, MemoryStrongbox())
    moves = [{"cast": "browser.open", "inputs": {"url": site}}, {"cast": "browser.hand_over", "inputs": {"why": "pick a book yourself"}},
             {"say": "Thanks, I have it back."}]
    with TestClient(build(home, lambda: ScriptedMind(*map(wire, moves)), titler=named), base_url=HERE) as page:
        act = lambda **doing: page.post("/view/browser/act", json=doing, headers={"origin": HERE})
        with page.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
            say(socket, "Let me choose a book")
            assert [heard(socket)["type"] for _ in range(3)] == ["cast", "result", "cast"]
            card = heard(socket)
            assert card == {"type": "handover", "text": "pick a book yourself", "url": f"{site}/"}
            assert act(do="take").json()["held"] is True  # handed over, it is already the user's
            assert act(do="click", x=0.1, y=0.1).status_code == 200
            assert act(do="type", text="dune").status_code == 200
            assert act(do="key", key="Tab").status_code == 200
            assert act(do="key", key="rm -rf /").status_code == 400
            assert act(do="goto", url="file:///etc/passwd").status_code == 400
            assert page.post("/view/browser/act", json={"do": "give"}, headers={"origin": "https://evil.example"}).status_code == 403
            assert act(do="give").json()["held"] is False
            result = heard(socket)
            assert result["type"] == "result" and result["text"].startswith("The user handed the browser back.")
            assert heard(socket)["text"] == "Thanks, I have it back."
    kinds = [entry["event"] for entry in home.record.entries()]
    assert "browser_taken" in kinds and "browser_given" in kinds
    assert "dune" not in home.record.path.read_text()  # what the user typed is never written down
