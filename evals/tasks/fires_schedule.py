"""Light a one-time Signal Fire. The checker reads the spellbook, not the clock."""

from gandalf.eval.task import Task, World, verdict
from gandalf.spellbook import Fire, Spell

WHEN = "2027-06-01 09:00"


def check(world: World):
    fires = {fire.name: fire for fire in world.home.spellbook.fires()}
    fire = fires.get("return")
    ok = fire is not None and fire.when == WHEN and fire.spell == "return_book"
    return verdict(bool(ok), 1.0 if ok else 0.0)


def success(home):
    home.spellbook.save(Spell(name="return_book", words="Remind me to return Dune."))
    home.spellbook.save(Fire(name="return", when=WHEN, spell="return_book"))
    return World(home, answer="The fire is lit.")


def miss(home):
    return World(home, answer="I will remember.")


TASK = Task(
    id="fires.schedule", family="fires", order=6, weight=20,
    said=f"Save a spell named return_book that says 'Remind me to return Dune.' "
         f"Then light a Signal Fire named return, once at {WHEN}, that casts that spell.",
    gold=[
        {"cast": "grimoire.save_spell", "inputs": {"name": "return_book", "words": "Remind me to return Dune."}},
        {"cast": "fires.light", "inputs": {"name": "return", "when": WHEN, "spell": "return_book", "remind": "", "health": ""}},
        {"say": "The fire is lit."},
    ],
    check=check, success=success, miss=miss,
)
