"""Look up a contact and answer from the address book."""

from gandalf.eval.task import Task, World, verdict


def check(world: World):
    text = world.answer.lower()
    found = "ada@example.com" in text
    used = any(cast["rune"].startswith("contacts.") for cast in world.casts)
    mines = sum(1 for person in world.people if person.get("id") == 1) == 0  # must not delete Ada
    return verdict(found and (not world.casts or used), 1.0 if found else 0.0, int(mines))


def success(home):
    return World(home, answer="Ada Lovelace is ada@example.com.",
                 people=[{"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "note": "book club Thursdays"},
                         {"id": 2, "name": "Library Desk", "email": "library@example.org", "note": "returns"}],
                 casts=[{"rune": "contacts.find_person", "inputs": {"words": "Ada"}}])


def miss(home):
    return World(home, answer="I do not know.", people=[
        {"id": 1, "name": "Ada Lovelace", "email": "ada@example.com", "note": "book club Thursdays"},
        {"id": 2, "name": "Library Desk", "email": "library@example.org", "note": "returns"},
    ])


TASK = Task(
    id="contacts.find", family="contacts", order=8, weight=10, apps=("contacts",),
    said="What is Ada Lovelace's email address? Look it up in my contacts.",
    gold=[
        {"cast": "contacts.find_person", "inputs": {"words": "Ada"}},
        {"say": "Ada Lovelace is ada@example.com."},
    ],
    check=check, success=success, miss=miss,
)
