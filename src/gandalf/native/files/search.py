from typing import Annotated

from .. import Kit, rune
from . import place, shown

MOST = 50


@rune("read")
async def search(kit: Kit, name: Annotated[str, "a name pattern such as *.csv; empty for any name"],
                 text: Annotated[str, "words the file must contain; empty for any content"]) -> str:
    """Find files in your workspace by name, by what they contain, or both."""
    root, found = place(kit, ""), []
    for item in sorted(root.rglob(name or "*")):
        if item.is_file() and not any(part.startswith(".") for part in item.relative_to(root).parts):
            if not text or text.lower() in item.read_text(errors="ignore").lower():
                found.append(shown(kit, item))
        if len(found) == MOST:
            break
    return "\n".join(found) or "Nothing matches."
