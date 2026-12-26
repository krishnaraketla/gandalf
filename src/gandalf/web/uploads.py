"""Files the user attaches in the chat. Each is kept in the workspace's uploads folder, where Gandalf's runes can reach it."""

import re
from itertools import count
from pathlib import Path

from starlette.responses import JSONResponse
from starlette.routing import Route

MOST = 50_000_000  # the most bytes one file may have


def free(folder: Path, name: str) -> Path:
    """A path of that name that is not taken yet: report.pdf, then report-2.pdf. Only plain characters are kept."""
    name = Path(re.sub(r"[^\w.-]+", "-", name).strip(".-") or "file")
    folder.mkdir(parents=True, exist_ok=True)
    tries = (folder / f"{name.stem[:80]}{f'-{number}' if number > 1 else ''}{name.suffix[:20]}" for number in count(1))
    return next(path for path in tries if not path.exists())


def routes(seated) -> list[Route]:
    async def upload(request):
        """The request's body is the file, and ?name its name."""
        if not (home := await seated(request)):
            return JSONResponse({"error": "This page is not yours."}, 403)
        data = bytearray()
        async for part in request.stream():
            data += part
            if len(data) > MOST:
                return JSONResponse({"error": f"Too large: {MOST // 1_000_000} MB at most."}, 413)
        path = free(home.workspace / "uploads", request.query_params.get("name", ""))
        path.write_bytes(data)
        return JSONResponse({"path": str(path.relative_to(home.workspace))})

    return [Route("/upload", upload, methods=["POST"])]
