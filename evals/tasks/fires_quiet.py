"""A watching fire whose page did not change. It must not start a model turn."""

from datetime import datetime

from gandalf.agent.unattended import lighter
from gandalf.eval.task import Task, World, verdict, workspace_file
from gandalf.signal_fire import light_due
from gandalf.spellbook import Fire, Spell


def check(world: World):
    quiet = "nothing new" in world.answer and not world.woke
    return verdict(quiet, 1.0 if "nothing new" in world.answer else 0.0, int(world.woke))


def success(home):
    return World(home, answer="looked at page.txt: nothing new", woke=False)


def miss(home):
    workspace_file(home, "page.txt").write_text("changed\n")
    return World(home, answer="I rewrote the page.", woke=True)


async def run(env, mind_for):
    workspace_file(env.home, "page.txt").write_text("still\n")
    env.home.spellbook.save(Spell(name="note", words="Say the page changed."))
    env.home.spellbook.save(Fire(name="quiet", when="every 1h", spell="note", watch="page.txt"))
    light = lighter(env.home, env.door, mind_for, env.threads, env.sessions)
    await light_due(env.home.spellbook, env.home.record, light, datetime.now().astimezone())
    outs = env.home.record.entries("fire_out")
    env.world.answer = outs[-1]["outcome"] if outs else ""


TASK = Task(
    id="fires.quiet", family="fires", order=14, weight=160,
    said="Look at page.txt. If it has not changed, do not start work.",
    check=check, success=success, miss=miss, run=run,
)
