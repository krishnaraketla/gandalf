"""The Watch page's data: a home's telemetry, summed (see watch/report.py), and the process measured now."""

import os

from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse
from starlette.routing import Route

from ..watch import process
from ..watch.report import report


def routes(seated) -> list[Route]:
    async def watch(request):
        home = await seated(request)
        if not home:
            return JSONResponse({}, 403)
        titles = {chat["id"]: chat["title"] for chat in home.chats.all()}
        budget = float(os.environ.get("GANDALF_BUDGET", 20))  # dollars a month
        found = await run_in_threadpool(report, home.root, budget, titles)  # SQLite blocks; the page's other requests should not wait
        return JSONResponse({**found, "process": process.sample(home.root)})

    return [Route("/watch", watch)]
