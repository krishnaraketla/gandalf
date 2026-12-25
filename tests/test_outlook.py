import json
import time

import httpx2
import pytest

from gandalf.mithril.signed import KEPT
from gandalf.native import outlook
from gandalf.native.outlook.connect import connect
from gandalf.native.outlook.draft import draft
from gandalf.native.outlook.inbox import inbox
from gandalf.native.outlook.read_message import read_message
from gandalf.native.outlook.send import send


class Kit:
    def __init__(self, home, door=None):
        self.home, self.door = home, door


@pytest.fixture
def mailbox(home, monkeypatch):
    """A signed-in person, and a fake Graph that records each request."""
    home.strongbox.put("outlook", KEPT, json.dumps({"access_token": "token-1", "expires_at": time.time() + 3600}))
    seen = []

    def graph(request: httpx2.Request) -> httpx2.Response:
        seen.append(request)
        if request.url.path == "/v1.0/me/messages" and request.method == "GET":
            return httpx2.Response(200, json={"value": [{"id": "m1", "subject": "Lunch", "from": {"emailAddress": {"address": "ada@example.com"}},
                                                        "receivedDateTime": "2026-12-14T09:00:00Z", "bodyPreview": "Tomorrow?"}]})
        if request.url.path.startswith("/v1.0/me/messages/m1"):
            return httpx2.Response(200, json={"subject": "Lunch", "from": {"emailAddress": {"address": "ada@example.com"}},
                                              "toRecipients": [{"emailAddress": {"address": "me@example.com"}}],
                                              "receivedDateTime": "2026-12-14T09:00:00Z", "body": {"content": "Tomorrow at noon?"}})
        return httpx2.Response(202 if request.url.path.endswith("sendMail") else 201, json={"subject": "Tea"})

    monkeypatch.setattr(outlook, "TRANSPORT", httpx2.MockTransport(graph))
    return seen


async def test_outlook_asks_to_connect_first(home):
    with pytest.raises(ValueError, match="outlook.connect"):
        await inbox(Kit(home), count="5")


async def test_the_inbox_lists_the_newest_messages_with_the_sign_in_as_bearer(home, mailbox):
    text = await inbox(Kit(home), count="5")
    assert "m1" in text and "ada@example.com" in text and "Lunch" in text and "Tomorrow?" in text
    [request] = mailbox
    assert request.headers["authorization"] == "Bearer token-1"
    assert request.url.params["$top"] == "5" and "receivedDateTime desc" in request.url.params["$orderby"]


async def test_a_message_is_read_as_plain_text(home, mailbox):
    text = await read_message(Kit(home), message="m1")
    assert "From: ada@example.com" in text and text.endswith("Tomorrow at noon?")
    assert mailbox[0].headers["prefer"] == 'outlook.body-content-type="text"'


async def test_a_draft_is_saved_and_nothing_is_sent(home, mailbox):
    text = await draft(Kit(home), to="ada@example.com", subject="Tea", body="Yes, at four.")
    assert "Nothing was sent" in text
    [request] = mailbox
    assert request.method == "POST" and request.url.path == "/v1.0/me/messages"
    assert json.loads(request.content)["toRecipients"] == [{"emailAddress": {"address": "ada@example.com"}}]


async def test_send_posts_the_message_to_send_mail(home, mailbox):
    text = await send(Kit(home), to="ada@example.com, bo@example.com", subject="Tea", body="Yes.")
    assert text == "Sent from Outlook to ada@example.com, bo@example.com."
    [request] = mailbox
    body = json.loads(request.content)
    assert request.url.path == "/v1.0/me/sendMail" and body["saveToSentItems"] is True
    assert [entry["emailAddress"]["address"] for entry in body["message"]["toRecipients"]] == ["ada@example.com", "bo@example.com"]


async def test_connect_signs_in_with_microsoft_personal_accounts(home, monkeypatch):
    seen = {}

    async def fake_sign_in(card, desk, strongbox, usher):
        seen.update(card=card, desk=desk, usher=usher)

    monkeypatch.setattr("gandalf.native.outlook.connect.sign_in", fake_sign_in)
    await connect(Kit(home, door=type("Door", (), {"usher": "the usher"})()))
    assert seen["card"].name == "outlook" and seen["card"].url == outlook.GRAPH
    assert seen["desk"]["token_endpoint"].startswith("https://login.microsoftonline.com/consumers/")
    assert seen["desk"]["resource_param"] is False and seen["usher"] == "the usher"
    assert "Mail.Send" in seen["card"].scopes and "offline_access" in seen["card"].scopes


async def test_outlook_lists_only_connect_until_the_account_is_signed_in(home):
    from mcp import Client
    from gandalf.gate import Doorkeeper, FixedGate
    from gandalf.native import Kit, offered, serve

    kit = Kit(home, Doorkeeper(FixedGate(True)))
    assert set(offered("outlook", kit)) == {"connect"}
    home.strongbox.put("outlook", KEPT, json.dumps({"access_token": "token-1", "expires_at": time.time() + 3600}))
    assert set(offered("outlook", kit)) == {"connect", "inbox", "read_message", "draft", "send"}
    home.strongbox.forget("outlook", KEPT)
    async with Client(serve("outlook", kit)) as client:
        assert [tool.name for tool in (await client.list_tools()).tools] == ["connect"]


def test_drafts_sends_and_connecting_ask_first_and_reading_does_not():
    kinds = {name: work.kind for name, work in outlook_runes().items()}
    assert kinds == {"connect": "write", "inbox": "read", "read_message": "read", "draft": "write", "send": "write"}


def outlook_runes():
    from gandalf.native import found
    return found()["outlook"]
