"""Calendar files in and out of the Horizon page."""

from asyncio import to_thread

from starlette.responses import JSONResponse, Response
from starlette.routing import Route

from ..horizon.ical import read, take, told, write


def routes(seated) -> list[Route]:
    async def bring_in(request):
        """The request's body is the file. With ?look it is only told what the file holds."""
        if not (home := await seated(request)):
            return JSONResponse({"error": "This page is not yours."}, 403)
        try:
            events, left = await to_thread(read, await request.body())
        except ValueError as problem:
            return JSONResponse({"error": str(problem)}, 422)
        if "look" in request.query_params:
            return JSONResponse({"holds": told(events, left), "events": len(events)})
        count = await to_thread(take, home.horizon, events)
        home.record.note("horizon", did="brought in", **count, by="horizon page")
        return JSONResponse(count)

    async def export(request):
        if not (home := await seated(request)):
            return Response(status_code=403)
        return Response(await to_thread(write, home.horizon.events()), media_type="text/calendar",
                        headers={"content-disposition": 'attachment; filename="horizon.ics"', "cache-control": "no-store"})

    return [Route("/horizon/export", export), Route("/horizon/import", bring_in, methods=["POST"])]
