import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from conftest import runes, script
from gandalf import watch
from gandalf.engine.atlas import Atlas
from gandalf.engine.caster import cast
from gandalf.engine.explorer import explore
from gandalf.engine.forge import forge
from gandalf.errors import RuneFailed
from gandalf.minds.scripted import ScriptedMind
from gandalf.proving.health import check_health
from gandalf.proving.prove import admit, prove
from gandalf.proving.repair import repair

RUNES = runes("one")


@pytest.fixture
def spans(monkeypatch):
    """Every finished span, kept in memory; read it as a dict of name to span.
    monkeypatch puts back whatever tracer was there, so test_watch.py's own keeps working in the same worker."""
    exporter = InMemorySpanExporter()
    provider = TracerProvider()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    monkeypatch.setattr(watch, "tracer", provider.get_tracer("test"))
    return lambda: {span.name: span for span in exporter.get_finished_spans()}


def leaks(found: dict, *words: str) -> list:
    """Attribute values that carry any of these words, such as a URL or an input."""
    values = [str(value) for span in found.values() for value in span.attributes.values()]
    return [value for value in values if any(word in value for word in words)]


async def test_a_cast_has_a_span_per_step_without_its_inputs(session, site, spans):
    await cast(RUNES["search_books"], session, query="Le Guin")
    found = spans()
    assert dict(found["cast search_books"].attributes) == {
        "gandalf.engine.app": "bookshelf", "gandalf.engine.rune": "search_books"}
    assert found["step goto"].attributes["gandalf.engine.step.action"] == "goto"
    assert found["step goto"].parent.span_id == found["cast search_books"].context.span_id
    assert leaks(found, "Le Guin", site, "http") == []


async def test_a_missed_locator_is_marked_on_its_step(session, spans):
    rune = RUNES["add_to_shelf"].model_copy(update={"targets": {**RUNES["add_to_shelf"].targets, "picker": ["#gone"]}})
    with pytest.raises(RuneFailed):
        await cast(rune, session, book="/book/1", shelf="reading")
    missed = spans()["step select"]
    assert missed.attributes["gandalf.engine.step.found"] is False
    assert missed.attributes["error.type"] == "RuneFailed"
    assert spans()["cast add_to_shelf"].attributes["error.type"] == "RuneFailed"


async def test_a_found_locator_is_marked_too(session, spans):
    await cast(RUNES["add_to_shelf"], session, book="/book/1", shelf="reading")
    assert spans()["step select"].attributes["gandalf.engine.step.found"] is True


async def test_exploring_counts_pages_and_steps(session, site, spans):
    atlas = await explore(session, budget=2)
    found = spans()
    attributes = found["explore bookshelf"].attributes
    assert attributes["gandalf.engine.pages"] == len(atlas.screens) == 2
    assert attributes["gandalf.engine.steps"] >= 2 and attributes["gandalf.engine.failures"] == 0
    assert "visit" in found and leaks(found, site, "http") == []


async def test_forging_counts_runes_and_retries(spans):
    mind = ScriptedMind('{"runes": [{"name": "search_books", "kind": "read"}]}', script("one"))
    await forge(Atlas(app="bookshelf", base_url="http://books.test"), mind, {"search_books": "find books"})
    attributes = spans()["forge bookshelf"].attributes
    assert attributes["gandalf.engine.runes"] == 1 and attributes["gandalf.engine.retries"] == 1


async def test_proving_counts_passes_and_failures(session, spans):
    await prove(RUNES["get_rating"].model_copy(update={"targets": {"rating": ["#nowhere"]}}), session)
    attributes = spans()["prove get_rating"].attributes
    assert attributes["gandalf.engine.passed"] == 0 and attributes["gandalf.engine.failed"] > 0


async def test_health_and_repair_count_what_broke_and_what_was_fixed(grimoire, session, redesigned, spans):
    for rune in RUNES.values():
        await admit(grimoire, rune, session)
    session.app.base_url = redesigned
    await check_health(grimoire, session)
    assert dict(spans()["health bookshelf"].attributes) == {
        "gandalf.engine.app": "bookshelf", "gandalf.engine.passed": 0, "gandalf.engine.failed": 3}
    await repair(grimoire, session, ScriptedMind(script("two")))
    attributes = spans()["repair bookshelf"].attributes
    assert attributes["gandalf.engine.tried"] == 3 and attributes["gandalf.engine.fixed"] == 3
