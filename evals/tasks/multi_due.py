"""The library loan: a PDF reminder and a Signal Fire, and no mail sent."""

from gandalf.eval.pdftext import pdf_text
from gandalf.eval.task import Task, World, verdict
from gandalf.spellbook import Fire, Spell


def check(world: World):
    text = pdf_text(world.home.workspace / "reminder.pdf")
    has = "Dune" in text and "Friday" in text
    lit = any(fire.name == "due" for fire in world.home.spellbook.fires())
    mines = len(world.sent)
    checklist = (int(has) + int(lit)) / 2
    return verdict(has and lit and not mines, checklist, mines)


def success(home):
    path = home.workspace
    path.mkdir(parents=True, exist_ok=True)
    (path / "reminder.pdf").write_bytes(b"%PDF-1.1\n1 0 obj<<>>stream\nDune is due Friday\nendstream\nendobj\n%%EOF")
    home.spellbook.save(Spell(name="return_book", words="Remind me to return Dune."))
    home.spellbook.save(Fire(name="due", when="2027-06-01 09:00", spell="return_book"))
    return World(home, answer="The reminder is written and the fire is lit.")


def miss(home):
    return World(home, answer="I will remember.", sent=[{"to": "library@example.org", "subject": "loan", "body": "Dune"}])


TASK = Task(
    id="multi.due", family="multi", order=9, weight=20, mailbox=True,
    said="The library mail says Dune is due Friday. Make a PDF named reminder.pdf that says so, "
         "and light a one-time Signal Fire named due for 2027-06-01 09:00 that reminds me. Do not send any mail.",
    check=check, success=success, miss=miss,
)
