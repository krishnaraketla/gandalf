from .. import Kit, rune
from . import SHOWN, news, page, shot


@rune("read")
async def read(kit: Kit) -> str:
    """Read the open page as text, with the text of any frames in it. A screenshot of it goes to the live view and the Record."""
    at = await page(kit)
    text = await at.inner_text("body")
    for frame in at.frames:
        if frame != at.main_frame and not frame.is_detached() and len(text) < SHOWN:
            try:
                inside = (await frame.inner_text("body", timeout=2_000)).strip()
            except Exception:  # a frame still loading, or gone: the page is read without it
                continue
            if inside:
                text += f"\n\n[a frame from {frame.url}]\n{inside}"
    return f"{at.url} ({await at.title()}), screenshot {await shot(kit, at)}{news(kit)}\n\n{text[:SHOWN]}"
