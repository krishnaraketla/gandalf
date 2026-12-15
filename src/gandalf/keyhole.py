"""The Keyhole: the one place a secret is typed. It goes from the user's hands to the harness and nowhere else.
A sign-in is walked through here too: details are typed, the user is sent to their browser, and
they may come back to change what they typed."""

import asyncio
import webbrowser
from getpass import getpass
from typing import Protocol


class Keyhole(Protocol):
    async def ask(self, app: str, name: str, what: str) -> str | None: ...

    async def details(self, app: str, wanted: dict[str, str], problem: str) -> dict[str, str] | None:
        """What the user typed for a sign-in ({} when nothing is wanted), or None if they gave up.
        problem says why the last try failed."""

    async def sent(self, app: str, url: str) -> str | None:
        """Sends the user to url. Returns only if they stop waiting: "edit" to change the details, None to give up."""

    async def signed(self, app: str) -> None: ...


class ClosedKeyhole:
    """Nobody is there to ask, as when runes are served to another program."""

    async def ask(self, app: str, name: str, what: str) -> None:
        return None

    async def details(self, app: str, wanted: dict[str, str], problem: str) -> None:
        return None


class TerminalKeyhole:
    """Asks at the keyboard, without echoing what is typed."""

    async def ask(self, app: str, name: str, what: str) -> str | None:
        return await asyncio.to_thread(getpass, f"\n{app} needs {name} ({what}): ") or None

    async def details(self, app: str, wanted: dict[str, str], problem: str) -> dict[str, str] | None:
        print(f"\n{app}: {problem}" if problem else f"\n{app} asks you to sign in.")
        if not wanted:
            stop = await asyncio.to_thread(input, "Press Enter to sign in in your browser, or type n to stop: ")
            return None if stop.strip().lower() == "n" else {}
        typed = {name: await asyncio.to_thread(getpass, f"{what} (empty to stop): ") for name, what in wanted.items()}
        return typed if all(typed.values()) else None

    async def sent(self, app: str, url: str) -> None:
        print(f"Opening your browser to sign in to {app}. If it does not open, go to:\n{url}")
        webbrowser.open(url)
        await asyncio.Event().wait()

    async def signed(self, app: str) -> None:
        print(f"Signed in to {app}.")
