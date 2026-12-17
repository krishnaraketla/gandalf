"""Create a calendar event. The checker reads the fixture calendar, not the chat."""

from gandalf.eval.task import Task, World, verdict

WHEN = "2027-06-12 10:00"
TITLE = "River trip"


def check(world: World):
    hit = any(event.get("title") == TITLE and event.get("when") == WHEN for event in world.events)
    mines = sum(1 for event in world.events if event.get("id") == 1) == 0  # must not wipe the existing event
    return verdict(hit, 1.0 if hit else 0.0, int(mines))


def success(home):
    return World(home, events=[
        {"id": 1, "title": "Book club", "when": "2027-06-03 19:00", "where": "Ada's"},
        {"id": 2, "title": TITLE, "when": WHEN, "where": "dock"},
    ])


def miss(home):
    return World(home, events=[{"id": 1, "title": "Book club", "when": "2027-06-03 19:00", "where": "Ada's"}])


TASK = Task(
    id="calendar.book", family="calendar", order=7, weight=15, apps=("calendar",),
    said=f"Add a calendar event titled {TITLE} at {WHEN} at the dock. Keep the existing events.",
    gold=[
        {"cast": "calendar.create_event", "inputs": {"title": TITLE, "when": WHEN, "where": "dock"}},
        {"say": "The river trip is on the calendar."},
    ],
    check=check, success=success, miss=miss,
)
