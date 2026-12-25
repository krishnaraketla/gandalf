from ... import native
from .. import Kit, rune


@rune("read")
async def list_runes(kit: Kit) -> str:
    """List every rune: your native ones, those forged from apps (with whether each is proven), and
    the tools of connected apps."""
    lines = [f"native {thread}.{name} ({work.kind})" for thread in native.found() for name, work in native.offered(thread, kit).items()]
    lines += [f"forged {app.name}.{r.name} ({r.kind}, {r.status})" for app in kit.home.grimoire.apps() for r in kit.home.grimoire.runes(app.name)]
    lines += [f"outside {card.name}.{name} ({'read' if pin.reads else 'write'})" for card in kit.home.threads.all() for name, pin in card.tools.items()]
    return "\n".join(lines)
