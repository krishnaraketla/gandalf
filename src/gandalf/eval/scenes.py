"""The live eval day. Official tasks stay in evals/tasks and are not loaded here."""

import importlib.util
import sys

from .suite import ROOT
from .task import Task

SCENES = ROOT / "evals" / "scenes"


def load() -> list[Task]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location("gandalf_eval_tuesday", SCENES / "tuesday.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    orders, ids = [task.order for task in module.TASKS], [task.id for task in module.TASKS]
    if len(orders) != len(set(orders)) or len(ids) != len(set(ids)):
        raise RuntimeError("two live turns share an order or an id")
    return sorted(module.TASKS, key=lambda task: task.order)


def prepare(home) -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location("gandalf_eval_tuesday", SCENES / "tuesday.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.prepare(home)
