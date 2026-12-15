"""The Strong Box: where secrets live. The mind, the chat and the Seeing-stone Record never see inside."""

import re
import shutil
import subprocess
from contextlib import suppress

import keyring
from keyring.errors import PasswordDeleteError


def parse(listing: str, service: str) -> list[tuple[str, str]]:
    """The (app, name) of each secret under this service in a keychain listing. A listing holds no value."""
    found = []
    for item in re.split(r"^keychain: ", listing, flags=re.M):
        svce, acct = re.search(r'"svce"<blob>="([^"]*)"', item), re.search(r'"acct"<blob>="([^"]*)"', item)
        if svce and acct and svce[1] == service and "/" in acct[1]:
            found.append(tuple(acct[1].split("/", 1)))
    return sorted(found)


def listed(service: str) -> list[tuple[str, str]]:
    """The secrets under this service, from the keychain's own listing (the Mac's `security` tool). No value is read."""
    if not shutil.which("security"):
        return []
    return parse(subprocess.run(["security", "dump-keychain"], capture_output=True, text=True, timeout=30).stdout, service)


class MemoryStrongbox:
    """Forgets everything when the program ends. For tests."""

    def __init__(self, house=None):
        self.secrets, self.others, self.house = {}, {}, house or self

    def of(self, owner: str):
        return self.others.setdefault(owner, MemoryStrongbox(self))

    def get(self, app: str, name: str) -> str | None:
        return self.secrets.get(f"{app}/{name}")

    def put(self, app: str, name: str, secret: str) -> None:
        self.secrets[f"{app}/{name}"] = secret

    def forget(self, app: str, name: str) -> None:
        self.secrets.pop(f"{app}/{name}", None)

    def names(self) -> list[tuple[str, str]]:
        return sorted(tuple(key.split("/", 1)) for key in self.secrets)


class Strongbox:
    """Kept in the operating system's own keychain. Each customer has a box of their own. The house
    is the owner's box: it also holds what is Gandalf's rather than any one person's, such as the
    client he signs in to Google as."""

    def __init__(self, owner: str = "", house=None):
        self.service, self.house = f"gandalf:{owner}" if owner else "gandalf", house or self

    def of(self, owner: str):
        return Strongbox(owner, self)

    def get(self, app: str, name: str) -> str | None:
        return keyring.get_password(self.service, f"{app}/{name}")

    def put(self, app: str, name: str, secret: str) -> None:
        keyring.set_password(self.service, f"{app}/{name}", secret)

    def forget(self, app: str, name: str) -> None:
        with suppress(PasswordDeleteError):
            keyring.delete_password(self.service, f"{app}/{name}")

    def names(self) -> list[tuple[str, str]]:
        """The (app, name) of each secret in this box. Only the names: the values stay in the keychain."""
        return listed(self.service)
