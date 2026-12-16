import json
import sqlite3
import time
from datetime import datetime, timedelta, timezone

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from starlette.testclient import TestClient

from conftest import wire
from gandalf import watch
from gandalf.home import Home
from gandalf.minds.scripted import ScriptedMind
from gandalf.strongbox import MemoryStrongbox
from gandalf.watch.process import sample
from gandalf.watch.store import SCHEMA
from gandalf.watch.sweep import sweep
from gandalf.web.app import build

HERE = "http://127.0.0.1"
SAID = "my bank pin is 4321"


@pytest.fixture
def spans():
    """Every span made in the test; each is also stamped with its home, as `watch.start` does."""
    kept, provider = InMemorySpanExporter(), TracerProvider()
    provider.add_span_processor(watch.Stamp())
    provider.add_span_processor(SimpleSpanProcessor(kept))
    watch.tracer = provider.get_tracer("test")
    yield kept.get_finished_spans
    watch.stop()


async def untitled(said: str) -> str:
    return ""


@pytest.fixture
def client(tmp_path):
    home = Home(tmp_path / "home", MemoryStrongbox())
    with TestClient(build(home, lambda: ScriptedMind(wire({"say": "Noted."})), titler=untitled),
                    base_url=HERE) as client:
        client.home = home
        yield client


def told(found) -> str:
    """Everything the spans say, to look for what must never be in them."""
    return repr([(span.name, dict(span.attributes)) for span in found])


def test_a_request_is_named_by_its_route_template_never_its_path(client, spans):
    assert client.get("/chats/secret-chat-id?q=hidden").status_code == 404
    client.get("/static/app.js")
    [made] = spans()
    assert made.name == "GET /chats/{chat}" and made.status.is_ok
    assert dict(made.attributes) == {"gandalf.home": str(client.home.root),
                                     "gandalf.web.route": "/chats/{chat}", "gandalf.web.status": 404}
    assert "secret" not in told(spans()) and "hidden" not in told(spans())


def test_a_chat_measures_each_message_the_first_event_and_the_disconnect(client, spans):
    with client.websocket_connect("ws://127.0.0.1/chat", headers={"origin": HERE}) as socket:
        socket.send_json({"text": SAID, "chat": ""})
        while socket.receive_json()["type"] != "say":
            pass
        while "ws turn" not in told(spans()):  # the turn's span ends just after its last event
            time.sleep(0.01)
        socket.send_json({"stop": True})
    found = {span.name: span for span in spans()}
    assert {"ws text", "ws turn", "ws stop", "ws closed"} <= found.keys()
    assert found["ws turn"].attributes["gandalf.web.first_event_ms"] >= 0
    assert found["ws closed"].attributes["gandalf.web.messages"] == 2
    assert "4321" not in told(spans())


def test_the_process_sample_measures_memory_cpu_files_programs_and_sizes(tmp_path):
    (tmp_path / "record.jsonl").write_text("x" * 1024)
    found = sample(tmp_path)
    assert {"memory_mb", "cpu_seconds", "open_files", "children", "uptime_seconds", "home_mb", "record_mb",
            "telemetry_mb"} <= found.keys()
    assert found["memory_mb"] > 1 and found["open_files"] > 0 and found["record_mb"] == 1024 / 1024 ** 2


def test_the_process_sample_leaves_out_what_it_cannot_measure(tmp_path):
    assert "record_mb" not in sample(tmp_path / "nowhere")


def call(db, days_ago: float, model: str, tokens: int, cost: float | None) -> None:
    started = (datetime.now(timezone.utc) - timedelta(days=days_ago)).isoformat(timespec="milliseconds")
    attributes = {"gen_ai.operation.name": "chat", "gen_ai.response.model": model, "gen_ai.usage.input_tokens": tokens,
                  "gen_ai.usage.output_tokens": 10, **({"gandalf.cost.usd": cost} if cost is not None else {})}
    db.execute("insert into spans values ('t', 's', null, 'chat', ?, 1, 1, ?)", (started, json.dumps(attributes)))


def test_the_sweep_keeps_old_spend_by_day_and_drops_old_spans(tmp_path):
    path = tmp_path / "telemetry.db"
    with sqlite3.connect(path) as db:
        db.executescript(SCHEMA)
        for days_ago, tokens in [(40, 100), (40, 200), (1, 999)]:
            call(db, days_ago, "claude-opus-5-5", tokens, 0.5)
        call(db, 40, "unpriced", 7, None)
        db.execute("insert into scores values ('t', 'c', 1, 'then')")
    sweep(path)
    sweep(path)  # a second sweep finds nothing old: nothing is counted twice
    db = sqlite3.connect(path)
    day = (datetime.now(timezone.utc) - timedelta(days=40)).date().isoformat()
    assert sorted(db.execute("select * from daily")) == [
        (day, "claude-opus-5-5", 2, 300, 20, 0, 0, 0, 1.0), (day, "unpriced", 1, 7, 10, 0, 0, 0, 0.0)]
    assert db.execute("select count(*) from spans").fetchone() == (1,)
    assert db.execute("select count(*) from scores").fetchone() == (1,)


def test_the_sweep_is_safe_on_a_new_db(tmp_path):
    sweep(tmp_path / "telemetry.db")
    assert sqlite3.connect(tmp_path / "telemetry.db").execute("select count(*) from daily").fetchone() == (0,)
