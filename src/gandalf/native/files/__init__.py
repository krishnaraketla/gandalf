"""files: Gandalf's workspace. Every path is inside the home's workspace folder; one that leads out is refused."""

from pathlib import Path

SHOWN = 20_000  # the most characters of a file the mind is shown


def place(kit, path: str) -> Path:
    root = kit.home.workspace.resolve()
    root.mkdir(parents=True, exist_ok=True)
    where = (root / path.strip().lstrip("/")).resolve()
    if where != root and root not in where.parents:
        raise ValueError(f"{path} is outside the workspace")
    return where


def shown(kit, where: Path) -> str:
    return str(where.relative_to(kit.home.workspace.resolve())) or "."


def made(kit, where: Path) -> str:
    """How a result names a file it made, so the chat can show it: a picture, a sound, a video, or a link to open."""
    return f"[file: {shown(kit, where)}]"


def fresh(kit, path: str, folder: str, suffix: str) -> Path:
    """The path asked for, or a new one in the folder; with the suffix the file must have."""
    from datetime import datetime
    where = place(kit, path or f"{folder}/{datetime.now():%Y%m%d-%H%M%S}{suffix}")
    if where.suffix.lower() != suffix:
        where = where.with_suffix(suffix)
    where.parent.mkdir(parents=True, exist_ok=True)
    return where
