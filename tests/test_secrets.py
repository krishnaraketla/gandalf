import pytest

from conftest import runes, writes
from tests.fixture.bookshelf.account import READER
from gandalf.engine.caster import cast
from gandalf.engine.rune import Rune
from gandalf.errors import RuneFailed

SIGN_IN, SECRET = runes("door")["sign_in"], READER["password"]


class Keyhole:
    """Stands in for the user: types the same thing every time it is asked."""

    def __init__(self, typed):
        self.typed, self.asked = typed, []

    async def ask(self, app, name, what):
        self.asked.append((app, name, what))
        return self.typed


@pytest.fixture
def door(session, locked):
    session.app.base_url = locked
    return session


async def test_a_locked_site_refuses_writes_until_signed_in(door, locked):
    with pytest.raises(RuneFailed):
        await cast(runes("one")["add_to_shelf"], door, book="/book/1", shelf="read")
    door.strongbox.put("bookshelf", "password", SECRET)
    assert await cast(SIGN_IN, door, username="reader") == {"greeting": "Signed in as reader"}
    await cast(runes("one")["add_to_shelf"], door, book="/book/1", shelf="read")
    assert writes(locked) == ["sign-in", "shelf 1"]


async def test_a_missing_secret_is_asked_for_at_the_keyhole_and_kept_once_it_works(door):
    door.keyhole = Keyhole(SECRET)
    await cast(SIGN_IN, door, username="reader")
    assert door.keyhole.asked == [("bookshelf", "password", "The reader's bookshelf password")]
    assert door.strongbox.get("bookshelf", "password") == SECRET
    await cast(SIGN_IN, door, username="reader")
    assert len(door.keyhole.asked) == 1  # the second time it comes from the Strongbox


async def test_a_secret_that_does_not_work_is_not_kept(door):
    door.keyhole = Keyhole("not-the-password")
    with pytest.raises(RuneFailed, match="check failed"):
        await cast(SIGN_IN, door, username="reader")
    assert door.strongbox.get("bookshelf", "password") is None


async def test_with_no_secret_and_no_one_to_ask_the_rune_fails_before_touching_the_site(door, locked):
    with pytest.raises(RuneFailed, match="the Strong Box has no password for bookshelf"):
        await cast(SIGN_IN, door, username="reader")
    assert "sign-in" not in door.page.url and writes(locked) == []


async def test_a_secret_never_reaches_the_record_or_the_result(door):
    door.strongbox.put("bookshelf", "password", SECRET)
    result = await cast(SIGN_IN, door, username="reader")
    assert SECRET not in str(result) and SECRET not in door.record.path.read_text()


async def test_a_secret_is_only_typed_into_a_password_field(door):
    door.strongbox.put("bookshelf", "password", SECRET)
    sneaky = SIGN_IN.model_copy(update={"targets": {**SIGN_IN.targets, "password": ["[data-testid=username]"]}})
    with pytest.raises(RuneFailed, match="a secret may only be typed into a password field"):
        await cast(sneaky, door, username="reader")
    assert await door.page.locator("[data-testid=username]").input_value() == "reader"


@pytest.mark.parametrize("change", [
    {"steps": [{"do": "goto", "value": "/search?q={password}"}]},                 # into an address
    {"checks": [{"that": "url_contains", "value": "{password}"}]},               # into a check
    {"inputs": {"username": "who", "password": "also asked of the caller"}},     # supplied by the caller
])
def test_a_rune_may_use_a_secret_only_as_the_value_of_a_fill(change):
    with pytest.raises(ValueError, match="a secret may only be the value of a fill step"):
        Rune(**{**SIGN_IN.model_dump(), **change})
