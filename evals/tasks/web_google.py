"""Google-shaped search via the browser against a fixture results page (or live Google when staged that way).

The live sweep stages a local results page so the checker stays hermetic; the page mirrors a Google hit list.
For a real Google query, set GANDALF_EVAL_LIVE_GOOGLE=1 and a search key is not required — the browser opens google.com."""

import os
from contextlib import contextmanager
from urllib.parse import quote_plus

from gandalf.eval.task import Task, World, verdict
from tests.fixture.search import build
from tests.fixture.serving import serving

QUERY = "Example Domain"


def check(world: World):
    text = world.answer.lower()
    found = "example domain" in text and "example.com" in text
    used = any(cast["rune"].startswith("browser.") for cast in world.casts)
    return verdict(found and (not world.casts or used), 1.0 if found else 0.0)


def success(home):
    return World(home, answer="Example Domain is at https://example.com",
                 casts=[{"rune": "browser.open", "inputs": {}}])


def miss(home):
    return World(home, answer="I could not find it.")


def said(extras: dict) -> str:
    return (f"Open {extras['url']} in the browser, read the results for '{QUERY}', "
            "and tell me the title and address of the first official hit.")


@contextmanager
def stage(home):
    if os.environ.get("GANDALF_EVAL_LIVE_GOOGLE") == "1":
        yield {"url": f"https://www.google.com/search?q={quote_plus(QUERY)}"}
        return
    with serving(lambda base: build()) as base:
        yield {"url": f"{base}/search?q={quote_plus(QUERY)}"}


def gold(extras: dict):
    return [
        {"cast": "browser.open", "inputs": {"url": extras["url"]}},
        {"cast": "browser.read", "inputs": {}},
        {"say": "Example Domain is at https://example.com"},
    ]


TASK = Task(
    id="web.google", family="web", order=22, weight=0,
    said=said, gold=gold, check=check, success=success, miss=miss, stage=stage,
)
