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
