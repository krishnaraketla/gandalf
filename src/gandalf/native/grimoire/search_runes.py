from typing import Annotated

from ... import native
from .. import Kit, rune


@rune("read")
async def search_runes(kit: Kit, words: Annotated[str, "words to look for in a rune's name or description"]) -> str:
    """Search the runes you can cast. Use this before casting; the sheet does not list them."""
    wanted = [word for word in words.lower().split() if word]
    if not wanted:
        return "Say a few words to search."
    found = []
    if kit.threads:
        for app in sorted(kit.threads):
            tools = sorted((await kit.threads[app].list_tools()).tools, key=lambda tool: tool.name)
            for tool in tools:
                found.append((f"{app}.{tool.name}", tool.description, (tool.input_schema or {}).get("properties") or {}))
    else:
        for app, runes in sorted(native.found().items()):
            for name, work in sorted(runes.items()):
                tool = native.tool(work)
                found.append((f"{app}.{name}", tool.description, tool.input_schema.get("properties") or {}))
    scored = []
    for name, description, properties in found:
        bare = description.rsplit(" (", 1)[0]
        text = f"{name} {bare}".lower()
        hits = sum(word in text for word in wanted)
        if not hits:
            continue
        named = sum(word in name.lower() for word in wanted)
        scored.append((hits + named, name, description, properties))
    scored.sort(key=lambda row: (-row[0], row[1]))
    lines = [f"- {name}({', '.join(properties)}): {description}" for _, name, description, properties in scored[:8]]
    return "\n".join(lines) or "No rune matches."
