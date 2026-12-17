import time
from types import SimpleNamespace
from typing import Annotated

from .. import Kit, rune
from . import ACCEPTING, NAME, page, watching


@rune("asks")  # accepting asks, naming the page; dismissing is how dialogs are answered anyway
async def answer_dialog(kit: Kit, answer: Annotated[str, "accept (OK, Yes, Leave) or dismiss (Cancel, No)"],
                        text: Annotated[str, "for a dialog that asks for words: what to answer. Otherwise empty"]) -> str:
    """Decide how the next ordinary dialog the page shows (a confirm such as "Are you sure?", or a prompt asking for
    words) is answered. Those are dismissed unless you accept one first: cast this, then do what makes the page show
    it. An accept holds for this site, for the next two minutes, and it never covers a payment, a sent message, a
    post, or a deleted account: those ask on the click that brings the dialog up."""
    how, at = answer.strip().lower(), await page(kit)
    if how not in ("accept", "dismiss"):
        raise ValueError(f"{answer!r} is neither accept nor dismiss")
    session = kit.sessions[NAME]
    if how == "dismiss":
        session.answer = None
        return "The next dialog will be dismissed."
    if stopped := watching(kit):
        return stopped
    session.answer = SimpleNamespace(url=at.url, text=text, until=time.monotonic() + ACCEPTING)
    return "The next dialog this site shows in the next two minutes will be accepted. Now do what makes the page show it."
