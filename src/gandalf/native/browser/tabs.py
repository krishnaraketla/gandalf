from .. import Kit, rune
from . import page, tabs_of


@rune("read")
async def tabs(kit: Kit) -> str:
    """List the browser's open tabs by number, and which one you are on."""
    at = await page(kit)
    lines = []
    for number, tab in enumerate(tabs_of(at.context), 1):
        try:
            title = await tab.title()
        except Exception:  # a tab between pages has no title yet
            title = ""
        lines.append(f"{number}. {title or '(no title)'}  {tab.url}{'  (you are here)' if tab is at else ''}")
    return "\n".join(lines)
