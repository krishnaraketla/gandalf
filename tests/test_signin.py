import asyncio
import json

import httpx
import pytest

from tests.fixture.mailbox.desk import CLIENT, build
from tests.fixture.serving import serving
from gandalf.customers import Customers
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.keyhole import ClosedKeyhole
from gandalf.mithril.admit import connect
from gandalf.mithril.outside import Thread
from gandalf.mithril.reach import reach
from gandalf.mithril.signed import KEPT
from gandalf.mithril.signin import desk_of

WRONG = {**CLIENT, "client_secret": "mistyped"}
UNKNOWN = {**CLIENT, "client_id": "nobody"}


class Usher:
    """The user at the sign-in: types each set of details in turn, and lets their browser follow the desk."""

    def __init__(self, *typed):
        self.typed, self.problems, self.signed_in = list(typed), [], False

    async def details(self, app, wanted, problem):
        self.wanted = wanted
        self.problems.append(problem)
        return self.typed.pop(0) if self.typed else None

    async def sent(self, app, url):
        async with httpx.AsyncClient(follow_redirects=True) as browser:
            page = await browser.get(url)
        if "Signed in" not in page.text:
            return "edit"  # the desk showed an error, so the user goes back to the card
        await asyncio.Event().wait()

    async def signed(self, app):
        self.signed_in = True


@pytest.fixture
def desk(request):
    with serving(lambda base: build(base, **getattr(request, "param", {}))) as address:
        yield Thread(name="mail", url=f"{address}/mcp")


def door(usher, answer=True):
    return Doorkeeper(FixedGate(answer), usher)


async def test_a_desk_that_registers_clients_needs_nothing_typed(home, desk):
    usher = Usher({})
    assert await connect(home, door(usher), desk) == "Done. mail is connected with 5 tools."
    assert usher.wanted == {} and usher.signed_in and home.threads.all()[0].sign_in
    async with reach(home.threads.all()[0], home.strongbox) as client:  # the kept token opens the mailbox
        assert "Book club" in (await client.call_tool("list_messages", {})).content[0].text


@pytest.mark.parametrize("desk", [{"registers": False}], indirect=True)
async def test_wrong_details_bring_the_card_back_until_they_are_right(home, desk):
    usher = Usher(UNKNOWN, WRONG, CLIENT)
    assert (await connect(home, door(usher), desk)).startswith("Done.")
    assert list(usher.wanted) == ["client_id", "client_secret"]
    assert usher.problems[0] == "" and usher.problems[1] == "Change the details and try again."
    assert "would not hand over a token (401 invalid_client). Check the client secret." in usher.problems[2]


@pytest.mark.parametrize("desk", [{"registers": False}], indirect=True)
async def test_giving_up_keeps_nothing(home, desk):
    assert await connect(home, door(Usher(WRONG)), desk) == "Not done: nobody signed in to mail"
    assert await connect(home, door(ClosedKeyhole()), desk) == "Not done: nobody signed in to mail"
    assert home.threads.all() == [] and home.strongbox.get("mail", KEPT) is None


async def test_tokens_live_in_the_strongbox_and_nowhere_else(home, desk):
    await connect(home, door(Usher({})), desk)
    kept = json.loads(home.strongbox.get("mail", KEPT))
    assert kept.keys() == {"access_token", "refresh_token", "token_endpoint", "client", "client_id", "expires_at"}
    written = (home.threads.root / "mail.yaml").read_text() + home.record.path.read_text()
    assert kept["access_token"] not in written and kept["refresh_token"] not in written
    assert home.record.entries("signed_in")[0]["app"] == "mail"


@pytest.mark.parametrize("desk", [{"life": 1}], indirect=True)
async def test_a_token_about_to_lapse_is_renewed_without_asking_anyone(home, desk):
    await connect(home, door(Usher({})), desk)
    first = json.loads(home.strongbox.get("mail", KEPT))["access_token"]
    async with reach(home.threads.all()[0], home.strongbox) as client:
        assert "Book club" in (await client.call_tool("list_messages", {})).content[0].text
    assert json.loads(home.strongbox.get("mail", KEPT))["access_token"] != first


async def test_a_lapsed_sign_in_leaves_the_thread_down_rather_than_opening_a_browser(home, desk):
    await connect(home, door(Usher({})), desk)
    home.strongbox.forget("mail", KEPT)
    with pytest.raises(Exception, match="needs you to sign in again"):
        reach(home.threads.all()[0], home.strongbox)


async def test_nobody_is_sent_to_a_desk_while_the_user_is_away(home, desk):
    usher, away = Usher({}), door(Usher({}))
    away.keyhole = usher
    async with away.turn(away=True):
        assert (await connect(home, away, desk)).startswith("Not done")
    assert usher.problems == []


async def test_a_server_with_no_desk_asks_for_no_sign_in(home):
    assert await desk_of(Thread(name="x", command=["x"])) is None


@pytest.mark.parametrize("desk", [{"registers": False}], indirect=True)
async def test_the_owner_types_the_client_once_and_a_customer_only_signs_in(home, desk):
    """The client is Gandalf's, kept by the house. The tokens are each person's own."""
    ana = Customers(home).home("ana")
    nobody_yet = await connect(ana, door(Usher({})), desk)
    assert nobody_yet.startswith("Not done: this Gandalf has no client for 127.0.0.1")
    await connect(home, door(Usher(CLIENT)), desk)
    usher = Usher({})
    assert (await connect(ana, door(usher), desk)).startswith("Done.")
    assert usher.wanted == {}  # nothing to type: she only signs in
    mine, hers = (json.loads(box.get("mail", KEPT)) for box in (home.strongbox, ana.strongbox))
    assert mine["access_token"] != hers["access_token"] and CLIENT["client_secret"] not in json.dumps(hers)
    house = home.strongbox.house.names()
    assert house and all(name in CLIENT for _, name in house)
    assert home.strongbox.house.get(house[0][0], "client_secret") == CLIENT["client_secret"]
    assert home.strongbox.names() == [("mail", KEPT)] and ana.strongbox.names() == [("mail", KEPT)]
    assert [card.name for card in ana.threads.all()] == ["mail"] and ana.record.path != home.record.path


@pytest.mark.parametrize("desk", [{"life": 1}], indirect=True)
async def test_a_customers_token_is_renewed_with_the_houses_client(home, desk):
    ana = Customers(home).home("ana")
    await connect(ana, door(Usher({})), desk)
    first = json.loads(ana.strongbox.get("mail", KEPT))["access_token"]
    async with reach(ana.threads.all()[0], ana.strongbox) as client:
        assert "Book club" in (await client.call_tool("list_messages", {})).content[0].text
    assert json.loads(ana.strongbox.get("mail", KEPT))["access_token"] != first


async def test_two_people_can_be_signing_in_at_once(home, desk):
    ana, ben = (Customers(home).home(name) for name in ("ana", "ben"))
    done = await asyncio.gather(connect(ana, door(Usher({})), desk), connect(ben, door(Usher({})), desk))
    assert done == ["Done. mail is connected with 5 tools."] * 2
    assert ana.strongbox.get("mail", KEPT) != ben.strongbox.get("mail", KEPT)
