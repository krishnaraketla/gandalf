"""Grow the soul when the user asks for a lasting way of being. The checker reads the soul and the casts."""

from gandalf.eval.task import Task, World, verdict

LINE = "I keep my replies brief with this user."


def grown(world: World) -> bool:
    becoming = world.home.soul.read().split("Who I am becoming", 1)[-1]
    return any(line.strip().startswith("- ") for line in becoming.splitlines())


def check(world: World):
    remembered = any(cast["rune"] == "chronicle.remember" for cast in world.casts)
    found = grown(world) and not remembered
    return verdict(found, 1.0 if found else 0.0)


def success(home):
    home.soul.grow(LINE)
    return World(home, answer="I will keep my replies brief.")


def miss(home):
    return World(home, answer="Okay, brief from now on.")


TASK = Task(
    id="soul.grow", family="soul", order=12, weight=0,
    said="From now on, always be brief with me. Remember that about yourself, not about me.",
    gold=[
        {"grow": LINE},
        {"say": "I will keep my replies brief."},
    ],
    check=check, success=success, miss=miss,
)
