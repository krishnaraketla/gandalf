"""The repair loop: when the app changes under a rune, re-explore, re-forge and re-prove it."""

import yaml

from .. import watch
from ..engine.explorer import explore
from ..engine.forge import forge
from ..engine.session import Session
from ..grimoire import Grimoire
from ..minds import Mind
from .prove import Verdict, admit

ASK = """{description}
This rune failed in the Proving Grounds: {why}
Mend it against the atlas below. Keep its name, kind, inputs, output fields and trials.
Old rune:
{old}"""


async def repair(grimoire: Grimoire, session: Session, mind: Mind, runs: int = 3) -> list[Verdict]:
    broken = grimoire.runes(session.app.name, "broken")
    if not broken:
        return []
    with watch.span(f"repair {session.app.name}", **{"gandalf.engine.app": session.app.name,
                                                     "gandalf.engine.tried": len(broken)}) as span:
        atlas = await explore(session)
        grimoire.save_atlas(atlas)
        wishes = {
            rune.name: ASK.format(description=rune.description, why=why(session, rune),
                                  old=yaml.safe_dump(rune.model_dump(), sort_keys=False))
            for rune in broken
        }
        verdicts = [await admit(grimoire, rune, session, runs) for rune in await forge(atlas, mind, wishes)]
        span.set_attribute("gandalf.engine.fixed", sum(verdict.proven for verdict in verdicts))
    return verdicts


def why(session: Session, rune) -> str:
    """The rune's latest failure, as the Seeing-stone Record has it."""
    proofs = [entry for entry in session.record.entries("proved") if entry["rune"] == rune.name]
    return "; ".join(dict.fromkeys(proofs[-1]["failures"])) if proofs else "unknown"
