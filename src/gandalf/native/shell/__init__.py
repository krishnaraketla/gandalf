"""shell: commands and code, run in a sandbox. The sandbox has no network, may write only in the
workspace, may read nothing in the user's home folder outside it, and is stopped after a time limit.
A command started in the background has a longer limit, writes what it prints to a log in the workspace,
and tells the user's chat when it ends. Where there is no sandbox (anything but macOS for now), nothing runs."""

import asyncio
import os
import shutil
import signal
import sys
from pathlib import Path

from ..files import place

PATIENCE = 60     # seconds a command may run
LONGEST = 4 * 3600  # seconds a background command may run
RUNNING = 4       # background commands at once
SHOWN = 8_000     # characters of output the mind is shown
PROFILE = """(version 1)
(allow default)
(deny network*)
(deny file-write*)
(allow file-write* (subpath "{workspace}") (literal "/dev/null"))
(deny file-read* (subpath "{home}"))
(allow file-read* (subpath "{workspace}"))
"""


def python(kit) -> Path:
    """The workspace's own Python, made on first use, so installed packages stay in the workspace."""
    venv = place(kit, ".venv")
    if not (venv / "bin" / "python").exists():
        import venv as maker
        maker.create(venv, with_pip=True)
    return venv / "bin" / "python"


async def spawn(kit, *command: str, out=asyncio.subprocess.PIPE) -> asyncio.subprocess.Process:
    """Starts a command in the sandbox; out is where what it prints goes."""
    if not shutil.which("sandbox-exec") or sys.platform != "darwin":
        raise ValueError("there is no sandbox on this machine, so nothing is run")
    workspace = place(kit, "")
    profile = PROFILE.format(workspace=workspace, home=Path.home().resolve())
    (temp := workspace / ".gandalf" / "tmp").mkdir(parents=True, exist_ok=True)  # its own temp folder: no other is writable
    bare = {"PATH": f"{workspace}/.venv/bin:/usr/bin:/bin:/usr/sbin:/sbin", "HOME": str(workspace), "TMPDIR": f"{temp}/", "LANG": "en_US.UTF-8"}
    return await asyncio.create_subprocess_exec("sandbox-exec", "-p", profile, *command, cwd=workspace, env=bare,
                                                stdout=out, stderr=asyncio.subprocess.STDOUT, start_new_session=True)


async def sandboxed(kit, *command: str) -> str:
    process = await spawn(kit, *command)
    try:
        out, _ = await asyncio.wait_for(process.communicate(), PATIENCE)
    except TimeoutError:
        await end(process)
        return f"Stopped after {PATIENCE} seconds."
    text = out.decode(errors="replace")
    clipped = text[-SHOWN:] if len(text) > SHOWN else text
    return f"exit {process.returncode}\n{clipped}".rstrip()


async def end(process: asyncio.subprocess.Process) -> None:
    """Stops a sandboxed command and everything it started."""
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    await process.wait()


def tail(log: Path, most: int = SHOWN) -> str:
    text = log.read_text(errors="replace") if log.exists() else ""
    return text[-most:] if len(text) > most else text
