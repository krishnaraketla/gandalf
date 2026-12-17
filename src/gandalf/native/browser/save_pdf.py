from datetime import datetime
from typing import Annotated

from .. import Kit, rune
from ..files import made, place, shown
from . import page, watching


@rune("asks")  # a PDF lands in the workspace with no card; a fire cannot save one
async def save_pdf(kit: Kit, path: Annotated[str, "where in your workspace, such as receipts/march.pdf; empty for one in pdfs/"]) -> str:
    """Save the open page as a PDF in the workspace, as printing it would, such as a receipt or a confirmation."""
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    where = place(kit, path or f"pdfs/{datetime.now():%Y%m%d-%H%M%S}.pdf")
    if where.suffix.lower() != ".pdf":
        where = where.with_suffix(".pdf")
    if where.is_dir():
        raise ValueError(f"{shown(kit, where)} is a folder")
    where.parent.mkdir(parents=True, exist_ok=True)
    await at.pdf(path=where, print_background=True)
    kit.home.record.note("browser_pdf", url=at.url, file=shown(kit, where))
    return f"Saved {at.url} as {shown(kit, where)} {made(kit, where)}"
