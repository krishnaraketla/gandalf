"""Health checks: proving never ends. Re-prove trusted runes so a broken one is flagged, not trusted."""

from .. import watch
from ..engine.session import Session
from ..grimoire import Grimoire
from .prove import Verdict, admit


async def check_health(grimoire: Grimoire, session: Session, runs: int = 1, writes: bool = False) -> list[Verdict]:
    """Writes are skipped unless asked for, because re-proving one needs the user's approval."""
    app = session.app.name
    with watch.span(f"health {app}", **{"gandalf.engine.app": app}) as span:
        verdicts = [await admit(grimoire, rune, session, runs)
                    for rune in grimoire.runes(app, "proven") if rune.kind == "read" or writes]
        passed = sum(verdict.proven for verdict in verdicts)
        span.set_attributes({"gandalf.engine.passed": passed, "gandalf.engine.failed": len(verdicts) - passed})
    return verdicts
