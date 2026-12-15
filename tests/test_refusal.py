import pytest

from conftest import runes
from gandalf.engine.caster import cast
from gandalf.engine.explorer import explore
from gandalf.errors import RuneFailed, SiteRefused


async def test_exploring_stops_when_the_site_challenges_the_browser(session, site):
    session.app.base_url = f"{site}/guarded"
    with pytest.raises(SiteRefused, match="refused this browser .status 202, x-amzn-waf-action: challenge."):
        await explore(session)


async def test_a_cast_fails_loudly_when_the_site_challenges_the_browser(session):
    with pytest.raises(RuneFailed, match="refused this browser"):
        await cast(runes("one")["open_book"], session, book="/guarded")
    assert "refused this browser" in session.record.entries("rune_cast")[0]["why"]


async def test_exploring_a_site_that_cannot_be_reached_is_an_error_not_an_empty_atlas(session):
    session.app.base_url = "http://127.0.0.1:9"  # nothing listens here
    with pytest.raises(SiteRefused, match="could not open any page"):
        await explore(session)
    assert session.record.entries("explore_failed")
