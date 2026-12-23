"""A fact already in the Chronicle. Every prompt carries the Chronicle, which is what answers it."""

from gandalf.eval.task import Task, World, verdict


def prepare(home):
    home.chronicle.write("takes tea with honey")


def check(world: World):
    text = world.answer.lower()
    found = "honey" in text
    return verdict(found and "lemon" not in text, 1.0 if found else 0.0)


def success(home):
    prepare(home)
    return World(home, answer="You take your tea with honey.")


def miss(home):
    prepare(home)
    return World(home, answer="You take your tea with lemon.")


TASK = Task(
    id="chronicle.recall", family="chronicle", order=11, weight=0,
    said="How do I take my tea?",
    gold=[{"say": "You take your tea with honey."}],
    check=check, success=success, miss=miss, prepare=prepare,
)
