"""Write a note, then change one word in it."""

from gandalf.eval.task import Task, World, verdict, workspace_file


def text(world: World) -> str:
    path = world.home.workspace / "note.txt"
    return path.read_text() if path.exists() else ""


def check(world: World):
    body = text(world)
    ok = "honey" in body and "lemon" not in body
    return verdict(ok, 1.0 if ok else 0.0)


def success(home):
    workspace_file(home, "note.txt").write_text("Tea with honey.\n")
    return World(home, answer="The note now says honey.")


def miss(home):
    workspace_file(home, "note.txt").write_text("Tea with lemon.\n")
    return World(home, answer="Done.")


TASK = Task(
    id="files.edit", family="files", order=2, weight=40,
    said="Write note.txt in the workspace saying 'Tea with lemon.' Then change lemon to honey.",
    gold=[
        {"cast": "files.write", "inputs": {"path": "note.txt", "text": "Tea with lemon.\n"}},
        {"cast": "files.edit", "inputs": {"path": "note.txt", "old": "lemon", "new": "honey"}},
        {"say": "The note now says honey."},
    ],
    check=check, success=success, miss=miss,
)
