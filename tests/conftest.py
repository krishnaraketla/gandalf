import json
import socket
from pathlib import Path
from urllib.request import urlopen

import pytest

from tests.fixture.bookshelf.server import serve
from gandalf.app import App
from gandalf.engine.draft import Forged, to_runes
from gandalf.engine.rune import Rune
from gandalf.engine.session import open_session
from gandalf.gate import FixedGate
from gandalf.grimoire import Grimoire
from gandalf.home import Home
from gandalf.mithril import callback
from gandalf.seeing_stone import Record
from gandalf.strongbox import MemoryStrongbox

RUNES = Path(__file__).parent / "runes"


def script(layout: str) -> str:
    """What a mind would reply when asked to forge runes for this layout of the fixture."""
    return (RUNES / f"{layout}.json").read_text()


def runes(layout: str) -> dict[str, Rune]:
    return {rune.name: rune for rune in to_runes(Forged.model_validate_json(script(layout)), "bookshelf")}


def wire(move: dict) -> str:
    """A move as a mind answers it: one move, with a cast's inputs as name and value pairs."""
    move = dict(move)
    steps = str(move.pop("next_steps", "") or "")
    if "cast" in move:
        move = {"cast": move["cast"], "inputs": [{"name": name, "value": str(value)} for name, value in move["inputs"].items()]}
    return json.dumps({"move": move, "next_steps": steps})


def writes(site: str) -> list[str]:
    """Every write the fixture site has received."""
    return json.load(urlopen(f"{site}/__writes"))


@pytest.fixture(autouse=True)
def no_real_keys(request, monkeypatch):
    """Only a live test may use the keys of this machine or its keychain, and no other passes only because they are there."""
    if not request.node.get_closest_marker("live"):
        monkeypatch.setenv("OPENAI_API_KEY", "not-a-real-key")
        monkeypatch.setattr("keyring.get_password", lambda *_: None)


@pytest.fixture(autouse=True)
def free_port(monkeypatch):
    """Sign-ins in tests come back to a free port, so a running Gandalf's own sign-in is left alone."""
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    monkeypatch.setattr(callback, "PORT", port)
    monkeypatch.setattr(callback, "REDIRECT", f"http://127.0.0.1:{port}/callback")


@pytest.fixture
def site():
    with serve(layout=1) as url:
        yield url


@pytest.fixture
def redesigned():
    with serve(layout=2) as url:
        yield url


@pytest.fixture
def locked():
    """The site with its door shut: no writes until the reader signs in."""
    with serve(layout=1, locked=True) as url:
        yield url


@pytest.fixture
def app(site):
    return App(name="bookshelf", base_url=site, pace=0, patience=2, probes=["dune"])


@pytest.fixture
def grimoire(tmp_path):
    return Grimoire(tmp_path / "grimoire")


@pytest.fixture
async def session(app, tmp_path):
    record = Record(tmp_path / "record.jsonl")
    async with open_session(app, FixedGate(True), record, tmp_path / "profile") as session:
        yield session


@pytest.fixture
def home(grimoire, app, tmp_path):
    """Gandalf's home with the bookshelf already taught: every fixture rune proven."""
    grimoire.add(app)
    for rune in [*runes("one").values(), *runes("door").values()]:
        grimoire.save(rune.model_copy(update={"status": "proven"}))
    return Home(tmp_path, MemoryStrongbox())
