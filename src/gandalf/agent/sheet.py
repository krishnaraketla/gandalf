"""The sheet the mind sees before each move: runes, spells, Signal Fires, the Horizon, and the Chronicle."""

from pathlib import Path

from ..home import Home
from ..horizon import line
from ..native import found as native_families

PROMPT = (Path(__file__).parent / "prompt.md").read_text()
SHEET = """Runes:
{runes}

Spells:
{spells}

Signal Fires:
{fires}

Horizon (what is still to come, each at the next time it is held):
{horizon}

Chronicle:
{chronicle}"""
NEAREST = 30  # how many coming events are shown before every move
LOOKUP = (
    "If they told you a fact to keep, cast chronicle.remember, or an event, horizon.add, before you search or say. "
    "If the answer lives outside this home, cast web.search before you say. "
    "Fetch a page with web.fetch when you need to read it. "
    "Home facts stay in this chat, past chats, the Chronicle, the Horizon, mail, a connected calendar, and files. "
    "If the user said not to use a tool, do not. "
    "If you still have work, say so and put that work in next_steps. "
    "Empty next_steps and no cast ends the turn."
)


async def ready(home: Home, threads: dict) -> tuple[str, dict[str, str]]:
    """The filled sheet, and each part's text so the turn can measure them."""
    book = home.spellbook
    parts = {
        "runes": await runes(threads), "chronicle": home.chronicle.read() or "(empty)",
        "spells": "\n".join(f"- /{spell.name}: {spell.words}" for spell in book.spells().values()) or "(none)",
        "fires": "\n".join(f"- {fire.name}: {fire.when}, {fire.does()}" for fire in book.fires()) or "(none)",
        "horizon": coming(home),
    }
    return SHEET.format(**parts), parts


def coming(home: Home) -> str:
    """The nearest events. The rest are counted, for horizon.list to find."""
    events = home.horizon.upcoming()
    more = [f"(and {len(events) - NEAREST} later: cast horizon.list)"] if len(events) > NEAREST else []
    return "\n".join([*(f"- {line(event)}" for event in events[:NEAREST]), *more]) or "(nothing yet)"


def nudge(first: bool) -> str:
    """The first move of a turn is reminded to look things up; later moves already have the sheet."""
    return f"\n\n{LOOKUP}" if first else ""


async def runes(threads: dict) -> str:
    families = native_families()
    native = [app for app in sorted(families) if app in threads]
    outside = [app for app in sorted(threads) if app not in families]
    groups = []
    for app in native + outside:
        tools = sorted((await threads[app].list_tools()).tools, key=lambda tool: tool.name)
        lines = []
        for tool in tools:
            schema = tool.input_schema or {}
            lines.append(f"- {app}.{tool.name}({needs(schema)}): {tool.description}")
            lines.extend(notes(schema))
        groups.append(app + "\n" + "\n".join(lines))
    return "\n\n".join(groups)


def needs(schema: dict) -> str:
    """A rune's inputs by name, with the type of any that is not a string."""
    kinds = {name: spec.get("type", "string") for name, spec in schema.get("properties", {}).items()}
    return ", ".join(name if kind == "string" else f"{name}: {kind}" for name, kind in kinds.items())


def notes(schema: dict) -> list[str]:
    """Each input's note, indented under the rune, when the schema has one."""
    found = []
    for name, spec in (schema.get("properties") or {}).items():
        if note := str(spec.get("description") or "").strip():
            found.append(f"    {name}: {note}")
    return found
