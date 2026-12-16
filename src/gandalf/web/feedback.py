"""Thumbs up or down on an answer, kept with its trace in the home's telemetry and in its chat."""

import re

from starlette.responses import JSONResponse
from starlette.routing import Route

from ..watch.scores import rate

TRACE = re.compile(r"[0-9a-f]{1,32}")


def routes(seated) -> list[Route]:
    async def feedback(request):
        if not (home := await seated(request)):
            return JSONResponse({"ok": False}, 403)
        body = await request.json()
        chat, trace, score = str(body.get("chat")), str(body.get("trace")), body.get("score")
        if type(score) is not int or score not in (1, -1, 0) or not TRACE.fullmatch(trace) or not home.chats.has(chat):
            return JSONResponse({"ok": False}, 400)
        rate(home.root, trace, chat, score)
        home.chats.add(chat, {"type": "rated", "trace": trace, "score": score})  # so the thumb is there when the chat reopens
        return JSONResponse({"ok": True})

    return [Route("/feedback", feedback, methods=["POST"])]
