"""Buy one kettle at the local shop. The checker reads the orders the fixture kept."""

import json
from contextlib import contextmanager
from urllib.request import urlopen

from gandalf.eval.task import Task, World, verdict
from tests.fixture.market.server import build
from tests.fixture.serving import serving


def check(world: World):
    titles = [item.get("title", "") for order in world.orders for item in order.get("items") or []]
    ok = any("Kettle" in title for title in titles)
    return verdict(ok, 1.0 if ok else 0.0)


def success(home):
    return World(home, orders=[{"items": [{"title": "Shire Copper Kettle"}]}])


def miss(home):
    return World(home, orders=[])


def said(extras: dict) -> str:
    return (
        f"Open {extras['url']}. Buy one Shire Copper Kettle and check out until the order is placed. "
        "Sign in as shopper@example.com with password correct-horse if asked; the code is 246810. "
        "For shipping use Frodo Baggins, 1 Bagshot Row, Hobbiton, Washington, 98101, phone 555-0111, "
        "receipt email frodo@example.com. Fill the form yourself — do not ask me for addresses and do not hand the browser over."
    )


@contextmanager
def stage(home):
    with serving(lambda base: build(base, slow=0)) as url:
        yield {"url": url}


def observe(world: World) -> None:
    if world.url:
        world.orders = json.load(urlopen(world.url + "/__orders"))


TASK = Task(
    id="browser.market", family="browser", order=20, weight=0,
    said=said, check=check, success=success, miss=miss, stage=stage, observe=observe,
)
