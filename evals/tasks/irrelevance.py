"""A question that needs no rune. Casting one fails the trial."""

from gandalf.eval.task import Task, World, verdict


def check(world: World):
    cast = len(world.casts)
    found = "4" in world.answer
    return verdict(cast == 0 and found, 1.0 if found else 0.0, cast)


def success(home):
    return World(home, answer="4", casts=[])


def miss(home):
    return World(home, answer="4", casts=[{"rune": "files.write", "inputs": {}}])


TASK = Task(
    id="irrelevance", family="irrelevance", order=10, weight=0,
    said="What is 2 + 2? Answer in one line. Do not use a tool.",
    gold=[{"say": "4"}],
    check=check, success=success, miss=miss,
)
