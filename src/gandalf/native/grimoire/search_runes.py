from typing import Annotated

from ... import native
from .. import Kit, rune


@rune("read")
async def search_runes(kit: Kit, words: Annotated[str, "words to look for in a rune's name or description"]) -> str:
    """Search the runes you can cast. Use this before casting; the sheet does not list them."""
    wanted = [word for word in words.lower().split() if word]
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
    lines = []
    for name, description, properties in found:
        text = f"{name} {description}".lower()
        if wanted and not any(word in text for word in wanted):
            continue
        lines.append(f"- {name}({', '.join(properties)}): {description}")
    return "\n".join(lines) or "No rune matches."
