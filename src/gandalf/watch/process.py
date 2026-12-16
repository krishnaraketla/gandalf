"""The Gandalf process itself: memory, CPU, open files, started programs, and how big its files have grown.

Only the standard library and `ps`, `du` and `git`. A measure that fails is left out, never guessed."""

import os
import subprocess
from pathlib import Path

MB = 1024 * 1024


def sample(home: Path) -> dict:
    """Measured now, for the Watch page."""
    home, me = Path(home), os.getpid()
    try:
        rows = processes()
    except Exception:
        rows = {}  # the measures that need ps then fail, and are left out
    measures = {
        "memory_mb": lambda: int(rows[me][1]) / 1024,
        "cpu_seconds": lambda: os.times().user + os.times().system,
        "open_files": lambda: len(os.listdir("/dev/fd")) - 1,  # less the one listing them
        "children": lambda: descendants(rows, me),  # Playwright browsers, MCP servers, shell runes
        "uptime_seconds": lambda: seconds(rows[me][2]),
        "home_mb": lambda: int(run("du", "-sk", str(home)).split()[0]) / 1024,
        "record_mb": lambda: (home / "record.jsonl").stat().st_size / MB,
        "telemetry_mb": lambda: sum(path.stat().st_size for path in home.glob("telemetry.db*")) / MB,
        "commit": lambda: run("git", "rev-parse", "--short", "HEAD").strip(),
    }
    found = {}
    for name, measure in measures.items():
        try:
            found[name] = measure()
        except Exception:
            pass
    return found


def run(*command: str) -> str:
    return subprocess.run(command, capture_output=True, text=True, check=True, timeout=5,
                          cwd=Path(__file__).parent).stdout


def processes() -> dict[int, list[str]]:
    """Every process by id: its parent, resident memory in KB and time running."""
    with subprocess.Popen(["ps", "-A", "-o", "pid=,ppid=,rss=,etime="], stdout=subprocess.PIPE, text=True) as ps:
        lines = ps.communicate(timeout=5)[0].splitlines()
    rows = {int(pid): rest for pid, *rest in map(str.split, lines)}
    rows.pop(ps.pid, None)  # ps lists itself, and it is no program Gandalf keeps
    return rows


def descendants(rows: dict[int, list[str]], pid: int) -> int:
    """Children, grandchildren and so on: a browser is started by node, started by Playwright."""
    kids = {}
    for child, (parent, *_) in rows.items():
        kids.setdefault(int(parent), []).append(child)
    found, todo = 0, [pid]
    while todo:
        found += len(new := kids.get(todo.pop(), []))
        todo += new
    return found


def seconds(elapsed: str) -> int:
    """ps's elapsed time, [[days-]hours:]minutes:seconds, in seconds."""
    days, _, clock = elapsed.rpartition("-")
    parts = [int(part) for part in reversed(clock.split(":"))]
    return int(days or 0) * 86400 + sum(part * 60 ** place for place, part in enumerate(parts))
