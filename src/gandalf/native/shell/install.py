import asyncio
import re
from typing import Annotated

from ...bare import bare
from .. import Kit, rune
from . import SHOWN, python

PINNED = r"[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?==[A-Za-z0-9.!+_-]+"


@rune("write")
async def install(kit: Kit, packages: Annotated[str, "Python packages with exact versions, such as pandas==2.2.3 requests==2.32.3"]) -> str:
    """Install Python packages into your workspace, for run_code. Every package needs an exact version."""
    wanted = packages.split()
    if not wanted or not all(re.fullmatch(PINNED, package) for package in wanted):
        raise ValueError("give each package with an exact version, such as pandas==2.2.3")
    process = await asyncio.create_subprocess_exec(str(python(kit)), "-m", "pip", "install", "--disable-pip-version-check", *wanted, env=bare(),
                                                   stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
    out, _ = await asyncio.wait_for(process.communicate(), 300)
    return f"exit {process.returncode}\n{out.decode(errors='replace')[-SHOWN:]}".rstrip()
