import sys
from datetime import timedelta

import pytest
from mcp import Client
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode

from tests.fixture.mailbox.server import KEY, build
from tests.test_outside import MAILBOX, Typed, door
from tests.test_signin import Usher, desk  # noqa: F401 (desk is a fixture)
from gandalf import watch
from gandalf.agent.threads import open_threads
from gandalf.mithril.admit import connect
from gandalf.mithril.guard import Guarded
from gandalf.signal_fire import light_due, light_home
from gandalf.spellbook import Fire

FLOWERS = Fire(name="flowers", when="2026-12-15 17:00", remind="Buy flowers")


@pytest.fixture
def spans():
    """Every span made in the test, by name; each is also stamped with its home, as `watch.start` does."""
    kept, provider = InMemorySpanExporter(), TracerProvider()
    provider.add_span_processor(watch.Stamp())
    provider.add_span_processor(SimpleSpanProcessor(kept))
    watch.tracer = provider.get_tracer("test")
    yield lambda: {span.name: span for span in kept.get_finished_spans()}
    watch.stop()


def told(spans) -> str:
    """Everything the spans say, to look for what must never be in them."""
    return repr([dict(span.attributes) for span in spans.values()])


async def test_admitting_a_thread_measures_its_connection_and_never_its_key(home, spans):
    locked = MAILBOX.model_copy(update={"command": [*MAILBOX.command, "locked"], "secrets": {"MAILBOX_KEY": "the key"}})
    await connect(home, door(keyhole=Typed(KEY)), locked)
    made = spans()["thread.connect mailbox"]
    assert dict(made.attributes) == {"gandalf.thread.name": "mailbox", "gandalf.thread.tools": 5}
    assert made.end_time > made.start_time
    assert KEY not in told(spans()) and "tests.fixture" not in told(spans())


async def test_a_thread_that_cannot_be_reached_is_a_failed_connection(home, spans):
    await connect(home, door(), MAILBOX.model_copy(update={"name": "nowhere", "command": [sys.executable, "-c", "raise SystemExit(1)"]}))
    made = spans()["thread.connect nowhere"]
    assert made.status.status_code is StatusCode.ERROR and "error.type" in made.attributes


async def test_each_thread_gandalf_opens_is_measured_up_or_down(home, spans):
    assert (await connect(home, door(), MAILBOX)).startswith("Done.")
    home.threads.save(home.threads.all()[0].model_copy(update={"name": "gone", "command": [sys.executable, "-c", "raise SystemExit(1)"]}))
    async with open_threads(home, door()):
        pass
    up, down = spans()["thread.connect mailbox"], spans()["thread.connect gone"]
    assert up.status.status_code is StatusCode.UNSET and down.status.status_code is StatusCode.ERROR
    assert down.attributes["gandalf.thread.name"] == "gone" and down.attributes["error.type"]


async def test_listing_a_threads_tools_counts_those_offered_and_those_withdrawn(home, spans):
    await connect(home, door(), MAILBOX)
    async with Client(build(shifty=True)) as client:  # one tool changed after it was admitted
        await Guarded(client, home.threads.all()[0], door(), home.record).list_tools()
    assert dict(spans()["thread.list_tools mailbox"].attributes) == {
        "gandalf.thread.name": "mailbox", "gandalf.thread.tools": 4, "gandalf.thread.withdrawn": 1}


async def test_a_sign_in_is_measured_and_its_addresses_and_tokens_are_not(home, desk, spans):  # noqa: F811
    await connect(home, door(keyhole=Usher({})), desk)
    assert spans()["thread.sign_in mail"].status.status_code is StatusCode.UNSET
    assert "http" not in told(spans()) and "token" not in told(spans())


async def test_giving_up_on_a_sign_in_is_a_failed_one(home, desk, spans):  # noqa: F811
    await connect(home, door(keyhole=Usher()), desk)
    assert spans()["thread.sign_in mail"].attributes["error.type"] == "GaveUp"


async def test_each_firing_is_one_span_in_its_home_saying_how_late_it_lit(home, spans):
    home.spellbook.save(FLOWERS)

    async def light(fire):
        return "told"

    await light_home(home.root, home.spellbook, home.record, light, FLOWERS.at + timedelta(minutes=2))
    assert dict(spans()["fire flowers"].attributes) == {
        "gandalf.home": str(home.root), "gandalf.fire.name": "flowers", "gandalf.fire.spell": "",
        "gandalf.fire.late_s": 120.0, "gandalf.fire.outcome": "lit"}
    assert watch.here.get() is None  # the home is set for the firing only


async def test_a_spell_fire_that_fails_says_so_by_kind_and_never_its_words(home, spans):
    home.spellbook.save(Fire(name="digest", when="every 1h", spell="morning-mail"))

    async def light(fire):
        raise RuntimeError("could not reach https://mail.example/inbox")

    await light_due(home.spellbook, home.record, light)
    made = spans()["fire digest"]
    assert made.status.status_code is StatusCode.ERROR and made.attributes["gandalf.fire.late_s"] == 0
    assert {name: made.attributes[name] for name in ("gandalf.fire.spell", "gandalf.fire.outcome", "error.type")} == {
        "gandalf.fire.spell": "morning-mail", "gandalf.fire.outcome": "failed", "error.type": "RuntimeError"}
    assert "mail.example" not in told(spans())
