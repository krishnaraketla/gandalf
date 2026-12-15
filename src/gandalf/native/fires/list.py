from datetime import datetime

from ...signal_fire import lit, next_burn
from .. import Kit, rune


@rune("read")
async def list(kit: Kit) -> str:
    """List the Signal Fires: what each does, when, and when it burns next."""
    now = datetime.now().astimezone()
    return "\n".join(f"{fire.name}: {fire.does()}, {fire.when}; next {next_burn(fire, lit(kit.home.record, fire.name), now):%a %d %b %H:%M}"
                     for fire in kit.home.spellbook.fires()) or "No Signal Fires are burning."
