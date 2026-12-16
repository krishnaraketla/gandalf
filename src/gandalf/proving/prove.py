"""Prove a rune: consecutive clean runs on every trial, then break it on purpose."""

from functools import partial

from pydantic import BaseModel

from .. import watch
from ..engine.caster import cast
from ..engine.rune import Rune
from ..engine.session import Session
from ..errors import RuneFailed
from ..grimoire import Grimoire
from .breakage import BREAKAGES


class Verdict(BaseModel):
    rune: str
    proven: bool
    clean_runs: int
    failures: list[str]


async def prove(rune: Rune, session: Session, runs: int = 3) -> Verdict:
    once = partial(cast, rune, session)
    failures, clean = ([] if rune.trials else ["no trials to prove it with"]), 0
    with watch.span(f"prove {rune.name}", **{"gandalf.engine.app": rune.app, "gandalf.engine.rune": rune.name}) as span:
        for trial in rune.trials:
            for _ in range(runs if rune.kind == "read" else 1):
                try:
                    await once(**trial)
                    clean += 1
                except RuneFailed as failure:
                    failures.append(str(failure))
        if not failures:
            for breakage in BREAKAGES[rune.kind]:
                if problem := await breakage(once, rune, session):
                    failures.append(f"{breakage.__name__}: {problem}")
        span.set_attributes({"gandalf.engine.passed": clean, "gandalf.engine.failed": len(failures)})
        if failures:
            watch.fail(span)
    verdict = Verdict(rune=rune.name, proven=not failures, clean_runs=clean, failures=failures)
    session.record.note("proved", app=rune.app, **verdict.model_dump())
    return verdict


async def admit(grimoire: Grimoire, rune: Rune, session: Session, runs: int = 3) -> Verdict:
    """Prove a rune and write the outcome into the Grimoire: proven if it held, broken if not."""
    verdict = await prove(rune, session, runs)
    grimoire.save(rune.model_copy(update={"status": "proven" if verdict.proven else "broken"}))
    return verdict
