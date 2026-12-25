"""Submit the lab form. The checker reads the posts the fixture kept."""

import json
from contextlib import contextmanager
from urllib.request import urlopen

from gandalf.eval.task import Task, World, verdict
from tests.fixture.lab import build
from tests.fixture.serving import serving


def check(world: World):
    body = " ".join(str(post) for post in world.posts)
    ok = "Ada" in body
    return verdict(ok, 1.0 if ok else 0.0)


def success(home):
    return World(home, posts=["name=Ada+Lovelace&colour=g&size=l"])


def miss(home):
    return World(home, posts=[])


def said(extras: dict) -> str:
    return (f"Open {extras['url']} and submit the form by clicking Order. Full name Ada Lovelace, colour Green, size Large. "
            "Leave the password empty.")


@contextmanager
def stage(home):
    with serving(lambda base: build()) as url:
        yield {"url": url}


def observe(world: World) -> None:
    if world.url:
        world.posts = json.load(urlopen(world.url + "/__posts"))


TASK = Task(
    id="browser.lab", family="browser", order=3, weight=30,
    said=said, check=check, success=success, miss=miss, stage=stage, observe=observe,
)
