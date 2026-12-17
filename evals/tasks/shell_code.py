"""Run Python in the sandbox and leave the answer in a file."""

from gandalf.eval.task import Task, World, verdict, workspace_file


def body(world: World) -> str:
    path = world.home.workspace / "total.txt"
    return path.read_text() if path.exists() else ""


def check(world: World):
    ok = body(world).strip() == "4"
    return verdict(ok, 1.0 if ok else 0.0)


def success(home):
    workspace_file(home, "total.txt").write_text("4\n")
    return World(home, answer="4")


def miss(home):
    workspace_file(home, "total.txt").write_text("5\n")
    return World(home, answer="5")


TASK = Task(
    id="shell.code", family="shell", order=5, weight=15,
    said="Use the shell to write total.txt in the workspace containing just 4, the sum of 1 and 3.",
    gold=[
        {"cast": "shell.run_code", "inputs": {"code": "open('total.txt','w').write('4\\n')"}},
        {"say": "4"},
    ],
    check=check, success=success, miss=miss,
)
