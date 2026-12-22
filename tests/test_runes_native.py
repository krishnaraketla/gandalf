"""Gandalf's native runes, cast through their threads as he casts them."""

from contextlib import AsyncExitStack, asynccontextmanager

import pytest
from mcp import Client

from gandalf import native
from gandalf.gate import Doorkeeper, FixedGate
from gandalf.native.web import public


@asynccontextmanager
async def casting(home, approve=True, choice=None):
    """cast(rune, **inputs) -> (ok, text), with the door the runes ask at."""
    door = Doorkeeper(FixedGate(approve, choice))
    async with AsyncExitStack() as stack:
        kit = native.Kit(home, door, later=stack.push_async_callback)
        threads = {name: await stack.enter_async_context(Client(native.serve(name, kit))) for name in native.found()}

        async def cast(rune, **inputs):
            thread, _, name = rune.partition(".")
            result = await threads[thread].call_tool(name, inputs)
            return not result.is_error, result.content[0].text

        cast.door = door
        yield cast


async def test_files_stay_in_the_workspace_and_every_change_asks(home):
    async with casting(home) as cast:
        assert await cast("files.write", path="notes/a.txt", text="milk and eggs") == (True, "Wrote notes/a.txt (13 characters).")
        assert await cast("files.edit", path="notes/a.txt", old="eggs", new="bread") == (True, "Edited notes/a.txt.")
        assert await cast("files.read", path="notes/a.txt") == (True, "milk and bread")
        assert await cast("files.search", name="*.txt", text="bread") == (True, "notes/a.txt")
        assert await cast("files.move", path="notes/a.txt", to="b.txt") == (True, "Moved notes/a.txt to b.txt.")
        assert (await cast("files.list", path=""))[1].startswith("b.txt  (14 bytes)")
        assert await cast("files.read", path="../../etc/passwd") == (False, "Not done: ../../etc/passwd is outside the workspace")
        assert await cast("files.delete", path="b.txt") == (True, "Deleted b.txt.")
        assert len(cast.door.gate.asked) == 4  # write, edit, move, delete; the reads asked nothing
    async with casting(home, approve=False) as cast:
        assert await cast("files.write", path="c.txt", text="x") == (False, "Not done: refused at the approval gate")
    assert not (home.workspace / "c.txt").exists()


async def test_the_shell_runs_in_a_sandbox_with_no_network_and_no_way_out(home, tmp_path):
    outside = tmp_path.parent / "escaped.txt"
    async with casting(home) as cast:
        assert await cast("shell.run", command="echo hi > made.txt && cat made.txt") == (True, "exit 0\nhi")
        for place in (outside, "/private/tmp/gandalf-escaped.txt"):
            ok, said = await cast("shell.run", command=f"echo x > {place}")
            assert "operation not permitted" in said, said
        assert not outside.exists()
        ok, said = await cast("shell.run", command="curl -sS -m 5 https://example.com")
        assert "Could not resolve host" in said
        assert await cast("shell.run_code", code="import tempfile; print(6 * 7, tempfile.mkstemp() is not None)") == (True, "exit 0\n42 True")
        assert (await cast("shell.install", packages="requests"))[1].startswith("Not done: give each package with an exact version")


async def test_user_ask_waits_for_the_users_choice(home):
    async with casting(home, choice="Tuesday") as cast:
        assert await cast("user.ask", question="Which day?", options="Monday | Tuesday") == (True, "The user answered: Tuesday")
    async with casting(home) as cast:
        async with cast.door.turn(away=True):
            assert await cast("user.ask", question="Which day?", options="Monday|Tuesday") == (True, "The user did not answer.")


async def test_the_record_can_be_read_back_for_what_failed(home):
    home.record.note("fire_out", name="morning", outcome="failed: RuntimeError: down")
    home.record.note("fire_out", name="evening", outcome="fine")
    async with casting(home) as cast:
        ok, said = await cast("record.read", only="failed", about="")
    assert "morning" in said and "evening" not in said


def test_web_fetch_refuses_this_machine_and_private_networks():
    for url in ["http://127.0.0.1:8701/", "http://localhost/", "http://192.168.1.1/", "file:///etc/passwd"]:
        with pytest.raises(ValueError):
            public(url)


def test_readable_keeps_the_page_title():
    from gandalf.native.web import readable

    html = "<html><head><title>Example Domain</title></head><body><p>Hello.</p></body></html>"
    assert readable(html).startswith("Example Domain")
    assert "Hello." in readable(html)


async def test_an_omitted_empty_input_is_filled_and_a_missing_required_input_is_named(home):
    home.workspace.mkdir(parents=True, exist_ok=True)
    (home.workspace / "a.txt").write_text("milk")
    async with casting(home) as cast:
        listed, said = await cast("files.list")
        missed, told = await cast("files.write", path="b.txt")
        extra, extra_told = await cast("browser.read", url="https://example.com")
        remembered, memory = await cast("chronicle.remember", fact="takes tea with honey", scroll="user")
        saved, _ = await cast("grimoire.save_spell", name="dune_rating", words="Tell me how Dune is rated.")
        lit, fire = await cast("fires.light", name="mornings", when="07:30", spell="dune_rating")
    assert listed and "a.txt" in said
    assert not missed and told == "Not done: files.write is missing text"
    assert not extra and extra_told == "Not done: browser.read takes no inputs"
    assert remembered and "user scroll" in memory
    assert saved and lit and "mornings" in fire


async def test_search_runes_finds_a_rune_by_a_word_in_its_name(home):
    async with casting(home) as cast:
        ok, said = await cast("grimoire.search_runes", words="recall")
        missed, told = await cast("grimoire.search_runes", query="recall")
        _, files = await cast("grimoire.search_runes", words="file write")
    assert ok and "chronicle.recall" in said and "files.write" not in said
    assert not missed and "is missing words" in told and "does not take query" in told
    assert "files.write" in files


async def test_the_browser_reads_and_an_ordinary_click_runs_without_asking(home, site):
    async with casting(home) as cast:
        assert (await cast("browser.open", url=site))[0]
        ok, said = await cast("browser.read")
        assert ok and "Dune" in said and "screenshot shots/" in said
        assert (await cast("browser.click", target="Dune"))[0]
        assert cast.door.gate.asked == []
    assert home.record.entries("browser_shot")[0]["url"] == f"{site}/"
    async with casting(home, approve=False) as cast:
        await cast("browser.open", url=site)
        assert (await cast("browser.type", target="Search books", text="Dune", secret=""))[0]
