from conftest import writes
from gandalf.engine.explorer import explore
from gandalf.engine.atlas import Control, Sighting
from gandalf.engine.observer import observe
from gandalf.engine.robots import rules
from gandalf.engine.safety import safe_urls


async def test_observer_reads_controls_and_outline(session, site):
    await session.page.goto(f"{site}/book/1")
    sighting = await observe(session.page)
    kinds = {control.name: control.kind for control in sighting.controls}
    assert kinds["Search books"] == "input"
    assert kinds["Add to shelf"] == kinds["Delete book"] == kinds["Sign out"] == "write"
    assert 'span[data-testid="rating"] "4.3"' in sighting.outline


async def test_outline_collapses_repeated_rows(session, site):
    await session.page.goto(f"{site}/search?q=e")
    outline = (await observe(session.page)).outline
    assert outline.count('li.result[data-testid="result"]') == 3  # two rows shown, then one "more like" line
    assert '… 4 more like li.result[data-testid="result"]' in outline


async def test_outline_keeps_what_a_mind_needs_to_write_selectors(session, site):
    await session.page.goto(f"{site}/book/1")
    outline = (await observe(session.page)).outline
    for line in ['main', 'form[method="post"][action="/book/1/shelf"]', 'option "to-read"', 'button "Delete book"']:
        assert line in outline


async def test_explorer_maps_the_site_without_writing(session, site):
    atlas = await explore(session)
    assert {"/", "/search?q", "/book/:id", "/shelf"} <= set(atlas.screens)
    assert "/sign-out" not in atlas.screens
    assert writes(site) == []
    assert len(session.record.entries("explored")) == len(atlas.screens)


async def test_explorer_respects_its_budget(session):
    assert len((await explore(session, budget=2)).screens) == 2


async def test_links_keep_to_robots_txt_but_a_search_probe_is_still_answered(session, site):
    allowed = await rules(session.page, site)
    link = lambda path: Control(tag="a", href=f"{site}{path}", kind="navigate")
    box = Control(tag="input", field="q", in_form=True, form_method="get", form_action=f"{site}/search", kind="input")
    sighting = Sighting(url=site, title="", controls=[link("/staff/rota"), link("/book/1"), box], outline="")
    assert safe_urls(sighting, site, ["dune"], allowed) == [f"{site}/book/1", f"{site}/search?q=dune"]


async def test_seed_pages_are_mapped_first(session):
    session.app.seeds = ["/book/3", "https://elsewhere.example/"]
    atlas = await explore(session, budget=1)
    assert list(atlas.screens) == ["/book/:id"]
