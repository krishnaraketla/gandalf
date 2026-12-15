import shutil
from typing import Annotated

from .. import Kit, rune
from . import place, shown


@rune("write")
async def delete(kit: Kit, path: Annotated[str, "the file or folder to delete"]) -> str:
    """Delete a file or folder in your workspace, and all it holds."""
    where = place(kit, path)
    if where == kit.home.workspace.resolve():
        raise ValueError("the workspace itself cannot be deleted")
    shutil.rmtree(where) if where.is_dir() else where.unlink()
    return f"Deleted {shown(kit, where)}."
