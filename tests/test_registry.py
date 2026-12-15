import pytest

from gandalf.mithril.registry import STARTERS, card_from, entry, resolve, seek, way

HOSTED = {"name": "com.example/docs", "remotes": [{"type": "streamable-http", "url": "https://docs.example.com/mcp"}]}
KEYED = {"name": "com.example/mail", "remotes": [
    {"type": "sse", "url": "https://mail.example.com/sse"},
    {"type": "streamable-http", "url": "https://mail.example.com/mcp",
     "headers": [{"name": "Authorization", "description": "Your API key", "isSecret": True}]}]}
PACKAGED = {"name": "io.github.someone/notes", "packages": [{
    "registryType": "npm", "identifier": "notes-mcp", "version": "1.2.3", "transport": {"type": "stdio"},
    "environmentVariables": [{"name": "NOTES_DIR", "isRequired": True}, {"name": "NOTES_TOKEN", "isSecret": True}]}]}
OUT_OF_REACH = [
    {"name": "com.example/tenant", "remotes": [{"type": "streamable-http", "url": "https://{tenant}.example.com/mcp"}]},
    {"name": "com.example/dotnet", "packages": [{"registryType": "nuget", "identifier": "X", "version": "1", "transport": {"type": "stdio"}}]},
    {"name": "com.example/floating", "packages": [{"registryType": "npm", "identifier": "x", "transport": {"type": "stdio"}}]},
]


def test_a_hosted_server_becomes_a_thread_to_its_address():
    card = card_from("docs", HOSTED)
    assert (card.url, card.secrets, card.found) == ("https://docs.example.com/mcp", {}, "com.example/docs")


def test_a_secret_header_is_named_on_the_card_and_kept_in_the_strongbox():
    assert card_from("mail", KEYED).secrets == {"Authorization": "Your API key"}
    assert way(KEYED) == "hosted at https://mail.example.com/mcp, needs Authorization"


def test_a_package_runs_at_the_exact_version_the_registry_lists():
    card = card_from("notes", PACKAGED, {"NOTES_DIR": "/tmp/notes"})
    assert card.command == ["npx", "-y", "notes-mcp@1.2.3"]
    assert (card.env, list(card.secrets)) == ({"NOTES_DIR": "/tmp/notes"}, ["NOTES_TOKEN"])


def test_a_setting_the_server_requires_must_be_given():
    with pytest.raises(ValueError, match="needs a value for NOTES_DIR"):
        card_from("notes", PACKAGED, {})


@pytest.mark.parametrize("server", OUT_OF_REACH)
def test_a_server_gandalf_cannot_reach_yet_says_so(server):
    assert way(server) == "cannot be reached yet"
    with pytest.raises(ValueError, match="no way in"):
        card_from("x", server, {})


async def test_seeking_asks_for_current_servers_and_drops_withdrawn_ones():
    asked = {}

    async def get(url, **params):
        asked.update(url=url, **params)
        official = "io.modelcontextprotocol.registry/official"
        return {"servers": [{"server": HOSTED, "_meta": {official: {"status": "active"}}},
                            {"server": KEYED, "_meta": {official: {"status": "deleted"}}}]}

    assert await seek("docs", get=get) == [HOSTED]
    assert (asked["search"], asked["version"]) == ("docs", "latest")


def test_every_starter_says_where_it_is_and_what_it_is():
    assert all(("found" in starter) != ("url" in starter) and starter["about"] for starter in STARTERS)


async def test_a_starter_with_its_own_address_needs_no_registry():
    card = await resolve("mail", "gmail")
    assert (card.name, card.url) == ("mail", "https://gmailmcp.googleapis.com/mcp/v1")
    assert await resolve("mail", "https://gmailmcp.googleapis.com/mcp/v1") == card  # however the mind names it


@pytest.mark.live
async def test_the_starters_listed_in_the_real_registry_are_there():
    for found in [starter["found"] for starter in STARTERS if "found" in starter]:
        assert (await entry(found))["name"] == found
