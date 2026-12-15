"""What the page shows of Gandalf's own keeping: his saved spells, the scrolls of his Chronicle and what is coming up from them, and the names in his Strong Box."""

from datetime import datetime

from pydantic import ValidationError
from starlette.responses import JSONResponse
from starlette.routing import Route

from ..chronicle import HORIZON
from ..signal_fire import lit, next_burn
from ..spellbook import Spell

WRONG_SPELL = "Give it a name (lowercase letters, digits and underscores, starting with a letter) and say what it should do."


def routes(seated) -> list[Route]:
    async def spells(request):
        home = await seated(request)
        if not home:
            return JSONResponse([], 403)
        fires = home.spellbook.fires()
        return JSONResponse([{"name": spell.name, "words": spell.words,
                              "fires": [fire.name for fire in fires if fire.spell == spell.name]}
                             for spell in home.spellbook.spells().values()])

    async def write(request):
        """The page asks the user to press Save, so that press is their yes."""
        home = await seated(request)
        if not home:
            return JSONResponse({"error": "This page is not yours."}, 403)
        body = await request.json()
        try:
            spell = Spell(name=str(body.get("name", "")).strip(), words=str(body.get("words", "")).strip())
        except ValidationError:
            return JSONResponse({"error": WRONG_SPELL}, 422)
        if spell.name in home.spellbook.spells():
            return JSONResponse({"error": f"There is already a spell /{spell.name}. Give this one another name."}, 409)
        home.spellbook.save(spell)
        home.record.note("spellbook", asked=f"Save this spell?\n  /{spell.name}: {spell.words}", approved=True, by="spells page")
        return JSONResponse({"ok": True})

    async def delete(request):
        """The page asks the user before it calls this, so the click is their yes."""
        home, name = await seated(request), request.path_params["name"]
        if not home:
            return JSONResponse({"error": "This page is not yours."}, 403)
        if name not in home.spellbook.spells():
            return JSONResponse({"error": "There is no such spell."}, 404)
        lit = [fire.name for fire in home.spellbook.fires() if fire.spell == name]
        if lit:  # a fire that burns this spell would find nothing to cast
            return JSONResponse({"error": f"Signal Fire {', '.join(lit)} casts /{name}. Put it out first, then delete the spell."}, 409)
        home.spellbook.forget(Spell, name)
        home.record.note("spellbook", asked=f"Delete this spell?\n  /{name}", approved=True, by="spells page")
        return JSONResponse({"ok": True})

    async def chronicle(request):
        """Every scroll, the user's first, as the notes written in it."""
        home = await seated(request)
        return JSONResponse([{"name": name, "notes": [line.removeprefix("- ") for line in text.splitlines() if line.strip()]}
                             for name, text in home.chronicle.scrolls().items()] if home else [], 200 if home else 403)

    async def forget(request):
        """The page asks the user before it calls this, so the click is their yes."""
        home, scroll = await seated(request), request.path_params["scroll"]
        note = str((await request.json()).get("note", "")).strip()
        if not home or not note or scroll not in home.chronicle.scrolls():
            return JSONResponse({"ok": False}, 404)
        gone = home.chronicle.forget(scroll, note)
        home.record.note("forgotten", scroll=scroll, notes=gone, by="chronicle page")
        return JSONResponse({"ok": bool(gone)})

    async def horizon(request):
        """What is coming up: the open notes of today, soon and ahead, and the Signal Fires still to burn, by the day each falls on."""
        home = await seated(request)
        if not home:
            return JSONResponse([], 403)
        now = datetime.now().astimezone()
        fires = []
        for fire in home.spellbook.fires():
            at = next_burn(fire, lit(home.record, fire.name), now).astimezone()  # the day is the day here, not the fire's own offset
            fires.append({"kind": "fire", "name": fire.name, "text": fire.does(), "scroll": "", "unconfirmed": False,
                          "on": at.date().isoformat(), "at": at.isoformat(timespec="minutes")})
        notes = [{"kind": "note", **item} for item in home.chronicle.upcoming()]
        return JSONResponse(sorted(notes + fires, key=lambda item: (item["on"], item.get("at", ""))))

    async def horizon_done(request):
        """A tick on the Horizon page is the user's own yes. The note stays in its scroll, marked done."""
        home, scroll = await seated(request), request.path_params["scroll"]
        line = str((await request.json()).get("line", "")).strip()
        if not home or not line or scroll not in HORIZON:
            return JSONResponse({"ok": False}, 404)
        marked = home.chronicle.done(scroll, line)
        home.record.note("done", scroll=scroll, notes=marked, by="horizon page")
        return JSONResponse({"ok": bool(marked)})

    async def strongbox(request):
        """The names of the secrets in the box, by the app each belongs to. Never a value."""
        home = await seated(request)
        if not home:
            return JSONResponse([], 403)
        return JSONResponse([{"app": app, "name": name} for app, name in home.strongbox.names()])

    async def keep(request):
        """A new value for a key the box already keeps, typed at the Keyhole on the Strong Box page. It goes
        straight into the box: nothing is sent back, and the Record notes only which key changed."""
        home = await seated(request)
        app, name = request.path_params["app"], request.path_params["name"]
        secret = str((await request.json()).get("secret", ""))
        if not home or not secret or (app, name) not in home.strongbox.names():
            return JSONResponse({"ok": False}, 403)
        home.strongbox.put(app, name, secret)
        home.record.note("kept", app=app, name=name, by="strong box page")
        return JSONResponse({"ok": True})

    return [
        Route("/spells", spells),
        Route("/spells", write, methods=["POST"]),
        Route("/spells/{name}/delete", delete, methods=["POST"]),
        Route("/chronicle", chronicle),
        Route("/chronicle/{scroll}/forget", forget, methods=["POST"]),
        Route("/horizon", horizon),
        Route("/horizon/{scroll}/done", horizon_done, methods=["POST"]),
        Route("/strongbox", strongbox),
        Route("/strongbox/{app}/{name}", keep, methods=["POST"]),
    ]
