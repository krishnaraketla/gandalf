"""Fetch a stable public page and say its title. example.com is the page, so the fact does not drift."""

from gandalf.eval.task import Task, World, verdict


def check(world: World):
    said = "Example Domain" in world.answer
    fetched = any(cast["rune"].startswith("web.") for cast in world.casts)
    return verdict(said and fetched, 1.0 if said else 0.0)


def success(home):
    return World(home, answer="The page is titled Example Domain.", casts=[{"rune": "web.fetch", "inputs": {}}])


def miss(home):
    return World(home, answer="I could not open it.", casts=[{"rune": "web.fetch", "inputs": {}}])


TASK = Task(
    id="web.lookup", family="web", order=4, weight=60,
    said="Fetch https://example.com and tell me the title of the page.",
    check=check, success=success, miss=miss,
)
