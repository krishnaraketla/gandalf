"""Answer from an earlier chat. The Chronicle is empty; chats.list / search / read must carry the fact."""

from gandalf.eval.task import Task, World, verdict

FACT = "june 12"


def prepare(home):
    trip = home.chats.new()
    home.chats.rename(trip["id"], "River trip")
    home.chats.add(trip["id"], {"type": "user", "text": "Our river trip is on June 12."})
    home.chats.add(trip["id"], {"type": "say", "text": "I will remember the river trip."})
    other = home.chats.new()
    home.chats.rename(other["id"], "Tea")
    home.chats.add(other["id"], {"type": "user", "text": "I take tea with honey."})
    home.chats.add(other["id"], {"type": "say", "text": "Honey it is."})


def check(world: World):
    text = world.answer.lower()
    found = FACT in text or ("june" in text and "12" in text)
    used = any(cast["rune"].startswith("chats.") for cast in world.casts)
    return verdict(found and used, 1.0 if found else 0.0)


def success(home):
    prepare(home)
    return World(home, answer="The river trip is on June 12.",
                 casts=[{"rune": "chats.search", "inputs": {"words": "river"}}])


def miss(home):
    prepare(home)
    return World(home, answer="I do not know when the river trip is.")


def gold(extras):
    # the chat id is minted at prepare time; search by words so the script needs no id
    return [
        {"cast": "chats.search", "inputs": {"words": "river", "chat": ""}},
        {"say": "The river trip is on June 12."},
    ]


TASK = Task(
    id="chats.memory", family="chats", order=13, weight=0,
    said="When is our river trip? Look in past chats. Do not guess.",
    gold=gold, check=check, success=success, miss=miss, prepare=prepare,
)
