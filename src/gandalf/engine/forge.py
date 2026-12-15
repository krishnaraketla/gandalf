"""The rune mapper: a mind reads the atlas and writes candidate runes for the actions we wish for."""

from pathlib import Path

from ..minds import Mind
from .atlas import Atlas
from .draft import Forged, to_runes
from .rune import Rune

PROMPT = (Path(__file__).parent / "forge_prompt.md").read_text()


async def forge(atlas: Atlas, mind: Mind, wishes: dict[str, str]) -> list[Rune]:
    """wishes maps a rune name to what it should do. Nothing is forged that was not wished for by name."""
    wanted = "\n".join(f"- {name}: {what}" for name, what in wishes.items())
    ask = f"App: {atlas.app}\nBase URL: {atlas.base_url}\n\nRunes wanted:\n{wanted}\n\n{render(atlas)}"
    try:
        runes = to_runes(await mind.ask(PROMPT, ask, Forged), atlas.app)
    except ValueError as problem:
        retry = f"{ask}\n\nYour last answer was rejected:\n{problem}\nAnswer again in full."
        runes = to_runes(await mind.ask(PROMPT, retry, Forged), atlas.app)
    return [rune for rune in runes if rune.name in wishes]


def render(atlas: Atlas) -> str:
    """The atlas as text for a mind: per screen, its notable controls and its outline."""
    screens = []
    for name, sighting in atlas.screens.items():
        controls = "\n".join(
            f"- {c.kind}: {c.tag} {c.name!r}" + (f" in a {c.form_method} form" if c.in_form else "")
            for c in sighting.controls if not (c.tag == "a" and c.kind == "navigate")
        )
        screens.append(f"## Screen {name}\nURL: {sighting.url}\nTitle: {sighting.title}\n"
                       f"Controls:\n{controls}\nOutline:\n{sighting.outline}")
    return "\n\n".join(screens)
