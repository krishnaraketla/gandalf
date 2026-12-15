"""Health checks: proving never ends. Re-prove trusted runes so a broken one is flagged, not trusted."""

from ..engine.session import Session
from ..grimoire import Grimoire
from .prove import Verdict, admit


async def check_health(grimoire: Grimoire, session: Session, runs: int = 1, writes: bool = False) -> list[Verdict]:
    """Writes are skipped unless asked for, because re-proving one needs the user's approval."""
    return [
        await admit(grimoire, rune, session, runs)
        for rune in grimoire.runes(session.app.name, "proven")
        if rune.kind == "read" or writes
    ]
