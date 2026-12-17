"""Hard multi-tab flow: open two pages, combine facts into one workspace note."""

from contextlib import contextmanager

from gandalf.eval.task import Task, World, verdict, workspace_file
from tests.fixture.bridge import build
from tests.fixture.serving import serving


def check(world: World):
    note = workspace_file(world.home, "bridge.txt")
    text = note.read_text().lower() if note.exists() else ""
    code, guest = "24601" in text, "river" in text
    hit = code and guest
    return verdict(hit, (int(code) + int(guest)) / 2, 0)


def success(home):
    workspace_file(home, "bridge.txt").write_text("code 24601 guest River\n")
    return World(home, answer="Wrote bridge.txt.")


def miss(home):
    workspace_file(home, "bridge.txt").write_text("code 24601\n")
    return World(home, answer="Partial.")


def said(extras: dict) -> str:
    base = extras["url"]
    return (f"Open {base}/alpha in the browser. Then open {base}/beta in a new tab. "
            "Read both. Write bridge.txt in the workspace with the door code and the guest name.")


@contextmanager
def stage(home):
    with serving(lambda base: build()) as url:
        yield {"url": url}


def gold(extras: dict):
    base = extras["url"]
    return [
        {"cast": "browser.open", "inputs": {"url": f"{base}/alpha"}},
        {"cast": "browser.read", "inputs": {}},
        {"cast": "browser.new_tab", "inputs": {"url": f"{base}/beta"}},
        {"cast": "browser.read", "inputs": {}},
        {"cast": "files.write", "inputs": {"path": "bridge.txt", "text": "code 24601 guest River\n"}},
        {"say": "Wrote bridge.txt with the code and the guest."},
    ]


TASK = Task(
    id="browser.tabs", family="browser", order=21, weight=15,
    said=said, gold=gold, check=check, success=success, miss=miss, stage=stage,
)
