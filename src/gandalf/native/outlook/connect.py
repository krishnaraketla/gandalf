from ...mithril.outside import Thread
from ...mithril.signin import sign_in
from .. import Kit, rune
from . import DESK, GRAPH, SCOPES


@rune("write")
async def connect(kit: Kit) -> str:
    """Connect Outlook for the user's own Microsoft account. The user signs in in their browser; Gandalf never sees the password."""
    await sign_in(Thread(name="outlook", url=GRAPH, scopes=SCOPES, sign_in=True), DESK, kit.home.strongbox, kit.door.usher)
    return "Outlook is connected. Gandalf can read the mail; a draft or a sent message asks the user first."
