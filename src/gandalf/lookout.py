"""The lookout: what a watching Signal Fire looks at, and what changed since it last looked. A public page is
read as text, with nothing of the user's sent; a workspace file is read as it is; a workspace folder is its list
of files, their sizes and when each last changed. What was seen is kept under the home's `looked/` folder."""

import difflib
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from .home import Home
from .names import PLAIN
from .native.web import page_text

MOST = 1500  # characters of a change told to the user, or to the spell it casts


def target(home: Home, watch: str) -> str:
    """The thing to watch, checked: a web address, or a path inside the workspace."""
    if urlsplit(watch).scheme in ("http", "https"):
        return watch
    root = home.workspace.resolve()
    where = (root / watch.strip().lstrip("/")).resolve()
    if where != root and root not in where.parents:
        raise ValueError(f"{watch} is outside the workspace; a fire watches a web address or a workspace path")
    return watch


async def look(home: Home, watch: str) -> str:
    if urlsplit(watch).scheme in ("http", "https"):
        return (await page_text(watch))[1]
    where = home.workspace.resolve() / target(home, watch).strip().lstrip("/")
    if where.is_dir():
        return "\n".join(f"{item.relative_to(where)}  {item.stat().st_size} bytes  {datetime.fromtimestamp(item.stat().st_mtime):%Y-%m-%d %H:%M}"
                         for item in sorted(where.rglob("*")) if item.is_file() and not item.name.startswith("."))
    return where.read_text(errors="replace") if where.exists() else "(not there)"


def changed(home: Home, name: str, now: str) -> str | None:
    """What changed since the fire last looked, as the lines that went and came; None the first time and when nothing did."""
    if not re.fullmatch(PLAIN, name):
        raise ValueError(f"{name} is not a fire's name")
    kept = Path(home.root) / "looked" / f"{name}.txt"
    before = kept.read_text() if kept.exists() else None
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(now)
    if before is None or before == now:
        return None
    lines = [line for line in difflib.unified_diff(before.splitlines(), now.splitlines(), lineterm="", n=0)
             if line[:1] in "+-" and not line.startswith(("+++", "---"))]
    said = "\n".join(lines) or "(only spacing changed)"
    return said if len(said) <= MOST else said[:MOST] + f"\n[... {len(said) - MOST} more characters]"
