"""The Horizon page's calendar: what is held between two days, and the user's own changes to it. What the user does here
is their own yes. The Record keeps what was done to which event, never its words."""

from datetime import date, datetime

from starlette.responses import JSONResponse
from starlette.routing import Route

from ..horizon import Event
from ..horizon.words import spoken
from ..signal_fire import lit, next_burn

FIELDS = ("title", "start", "end", "where", "notes", "repeats", "until")


def fires(home, first: date, last: date) -> list[dict]:
    """Each Signal Fire at the next time it burns, if that is within these days. They are set and put out elsewhere."""
    now, items = datetime.now().astimezone(), []
    for fire in home.spellbook.fires():
        at = next_burn(fire, lit(home.record, fire.name), now).astimezone()  # the day is the day here, not the fire's own offset
        if first <= at.date() <= last:
            start = f"{at:%Y-%m-%d %H:%M}"
            items.append({"kind": "fire", "id": fire.name, "title": fire.remind or fire.does(), "on": start[:10], "start": start, "end": ""})
    return items


def said(problem: ValueError) -> str:
    """The reason in plain words, without what the checker adds around it."""
    first = problem.errors()[0] if hasattr(problem, "errors") else {"msg": str(problem), "loc": ()}
    return "Give it a title." if "title" in first["loc"] else first["msg"].removeprefix("Value error, ")


def routes(seated) -> list[Route]:
    async def horizon(request):
        home, asked = await seated(request), request.query_params
        if not home:
            return JSONResponse([], 403)
        try:
            first, last = (date.fromisoformat(asked.get(name, "")) for name in ("start", "end"))
            events = [{"kind": "event", "repeating": spoken(item["repeats"]), **item} for item in home.horizon.between(first, last)]
        except ValueError as problem:
            return JSONResponse({"error": said(problem)}, 422)
        return JSONResponse(sorted(events + fires(home, first, last), key=lambda item: item["start"]))

    def changing(did: str, change):
        """One answer for every change: who may, what went wrong, and a note in the Record."""
        async def answer(request):
            if not (home := await seated(request)):
                return JSONResponse({"error": "This page is not yours."}, 403)
            try:
                event = change(home.horizon, request.path_params.get("id", ""), await request.json())
            except ValueError as problem:
                return JSONResponse({"error": said(problem)}, 422)
            id = event.id if isinstance(event, Event) else request.path_params["id"]
            home.record.note("horizon", did=did, id=id, by="horizon page")
            return JSONResponse({"ok": True, "id": id})
        return answer

    def fields(body: dict) -> dict:
        return {name: str(body[name]) for name in FIELDS if name in body}

    changes = {
        "/horizon": ("added", lambda kept, _, body: kept.add(**{"title": "", "start": "", **fields(body)})),
        "/horizon/{id}": ("changed", lambda kept, id, body: kept.change(id, **fields(body), unconfirmed=False)),
        "/horizon/{id}/done": ("done", lambda kept, id, body: kept.mark(id, str(body.get("day", "")), body.get("done") is not False)),
        "/horizon/{id}/cancel": ("cancelled", lambda kept, id, body: kept.cancel(id, str(body.get("day", "")))),
    }
    return [Route("/horizon", horizon), *(Route(path, changing(*change), methods=["POST"]) for path, change in changes.items())]
