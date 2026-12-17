"""The tasks under evals/tasks, in the order a $5 stop should meet them."""

import importlib.util
import sys
from pathlib import Path

from .task import Task

ROOT = Path(__file__).resolve().parents[3]  # the repo, so the tasks live beside the package
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TASKS = ROOT / "evals" / "tasks"


def load() -> list[Task]:
    found = []
    for path in sorted(TASKS.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"gandalf_eval_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        found.append(module.TASK)
    orders, ids = [task.order for task in found], [task.id for task in found]
    if len(orders) != len(set(orders)) or len(ids) != len(set(ids)):
        raise RuntimeError("two tasks share an order or an id")
    return sorted(found, key=lambda task: task.order)
