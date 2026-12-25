"""Each home is one user of Gandalf, and each home has a scheduler of its own.
That scheduler lights only that home's Signal Fires, every minute."""

import hashlib
import os
import subprocess
import sys
from pathlib import Path

from .home import personal_home

REPO = Path(__file__).resolve().parents[2]
LIGHT = REPO / "deploy" / "fires" / "light.sh"
TEMPLATE = REPO / "deploy" / "fires" / "com.gandalf.fires.plist"
DEFAULT = "com.gandalf.fires"


def label(root: Path) -> str:
    """The default home keeps the original launchd name. Every other home gets a name of its own."""
    resolved = Path(root).resolve()
    if resolved == (REPO / "gandalf-home").resolve():
        return DEFAULT
    return f"{DEFAULT}." + hashlib.sha256(str(resolved).encode()).hexdigest()[:10]


def plist(root: Path, log: Path) -> str:
    home = str(Path(root).resolve())
    return (TEMPLATE.read_text()
            .replace("__LABEL__", label(root))
            .replace("__LIGHT__", str(LIGHT))
            .replace("__HOME__", home)
            .replace("__LOG__", str(log)))


def crontab(rows: list[str], root: Path) -> list[str]:
    """The cron rows with this home's own row fresh. Other homes' rows and the user's own stay as they are.
    A row from before homes had their own names no home, and lights the default one, so only that home replaces it."""
    mine = [f"GANDALF_HOME={root} "] + ([f"* * * * * {LIGHT} "] if label(root) == DEFAULT else [])
    kept = [row for row in rows if not any(mark in row for mark in mine)]
    return [*kept, f"* * * * * GANDALF_HOME={root} {LIGHT} >> {Path.home() / 'gandalf-fires.log'} 2>&1"]


def ensure(root: Path) -> None:
    """Installs or refreshes this home's scheduler. Eval homes and tests are left alone."""
    if os.environ.get("PYTEST_CURRENT_TEST") or os.environ.get("GANDALF_SCHEDULER") == "off":
        return
    if not personal_home(root):
        return
    root = Path(root).resolve()
    LIGHT.chmod(LIGHT.stat().st_mode | 0o111)
    if sys.platform == "darwin":
        agents = Path.home() / "Library/LaunchAgents"
        logs = Path.home() / "Library/Logs"
        agents.mkdir(parents=True, exist_ok=True)
        logs.mkdir(parents=True, exist_ok=True)
        name, log = label(root), logs / f"{label(root)}.log"
        path = agents / f"{name}.plist"
        path.write_text(plist(root, log))
        uid = os.getuid()
        subprocess.run(["launchctl", "bootout", f"gui/{uid}", str(path)], capture_output=True)
        subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(path)], check=True, capture_output=True)
        return
    if sys.platform.startswith("linux"):
        rows = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout.splitlines()
        subprocess.run(["crontab", "-"], input="\n".join(crontab(rows, root)) + "\n", text=True, check=True)
