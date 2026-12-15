from typing import Annotated

from ...mithril import registry
from ...mithril.outside import brief
from .. import Kit, rune


@rune("read")
async def seek(kit: Kit, word: Annotated[str, "one word from the app's name, such as gmail or notion"]) -> str:
    """Look for an app that already speaks MCP. If the app's own maker publishes a server (a starter),
    only that is returned. Only when there is none does it search the MCP Registry, where anyone can
    publish, so those are third-party leads, not endorsements."""
    official = registry.starters(word)  # the app's own maker's server, hand-checked: always the first choice
    if official:
        kit.home.record.note("seek", word=word, found=len(official), official=True)
        return "\n".join(official)
    found = [(server, registry.way(server)) for server in await registry.seek(word, most=30)]
    leads = [f"third-party registry {brief(s['name'])}: {brief(s.get('description'), 70)} [{brief(how)}]"
             for s, how in found if "cannot" not in how]
    kit.home.record.note("seek", word=word, found=len(leads), official=False)
    return "\n".join(leads) or f"Nothing found for {word}."
