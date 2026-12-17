import json
from typing import Annotated

from .. import Kit, rune
from . import landed, locate, page, ready, watching

MOST = 30  # fields in one form


@rune("asks")  # one card shows every field and what goes in it, and the page
async def fill(kit: Kit, fields: Annotated[str, 'the form as JSON, each field\'s label to its value, such as {"First name": "Ana", '
                                              '"Country": "Portugal", "Send me news": "no"}. A list takes the option\'s words, '
                                              'a checkbox yes or no']) -> str:
    """Fill in several fields of a form on the open page at once: text fields, drop-down lists, checkboxes and radio
    buttons. It does not send the form, and it does not ask: click its button after. Passwords go with browser.type."""
    try:
        wanted = json.loads(fields)
    except json.JSONDecodeError:
        raise ValueError("fields is not JSON: give an object of each field's label to its value") from None
    if not isinstance(wanted, dict) or not wanted:
        raise ValueError("fields is an object of each field's label to its value")
    if len(wanted) > MOST:
        raise ValueError(f"fill at most {MOST} fields at once")
    at = await page(kit)
    if stopped := watching(kit):
        return stopped
    filling, frames = [], set()
    for label, value in wanted.items():
        if not isinstance(value, (str, int, float, bool)):
            raise ValueError(f"the value for {label!r} is not text")
        value = ("yes" if value else "no") if isinstance(value, bool) else str(value)
        found, frame = await locate(at, label, field=True)
        try:
            filling.append(await ready(found, value))
        except ValueError as problem:
            raise ValueError(f"{label!r}: {problem}") from None
        frames.add(frame)
    if len(frames) > 1:
        raise ValueError("those fields are in different frames; fill each frame's fields on their own")
    for work in filling:
        await work()
    return f"Filled in {', '.join(map(repr, wanted))}. The form is not sent yet. {await landed(kit)}"
