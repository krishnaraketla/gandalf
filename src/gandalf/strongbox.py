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
    """Forgets everything when the program ends. For tests. A person's box and the house's box are separate."""

    def __init__(self, house=None):
        self.secrets, self.others = {}, {}
        if house is None:
            vault = object.__new__(MemoryStrongbox)
            vault.secrets, vault.others, vault.house, vault.may_install = {}, {}, vault, False
            self.house, self.may_install = vault, True
        else:
            self.house, self.may_install = house, False

    def of(self, owner: str):
        return self.others.setdefault(owner, MemoryStrongbox(self.house))

    def get(self, app: str, name: str) -> str | None:
        return self.secrets.get(f"{app}/{name}")

    def put(self, app: str, name: str, secret: str) -> None:
        self.secrets[f"{app}/{name}"] = secret

    def forget(self, app: str, name: str) -> None:
        self.secrets.pop(f"{app}/{name}", None)

    def names(self) -> list[tuple[str, str]]:
        return sorted(tuple(key.split("/", 1)) for key in self.secrets)


HOUSE = "gandalf:house"  # the installation's own keychain service, not any person's
CLIENT_NAMES = ("client_id", "client_secret")  # an OAuth client Gandalf signs in as; a person's box never lists these
HOUSE_KEYS = {
    ("web", "tavily_key"),
    ("web", "google_cse_key"),  # Google Programmable Search API key
    ("web", "google_cse_cx"),   # the search engine id (cx)
}  # the installation's own keys, shared by everyone who uses this Gandalf


def belongs_to_house(app: str, name: str) -> bool:
    """A secret of the installation: an OAuth client, or a key Gandalf uses for everyone."""
    return (app, name) in HOUSE_KEYS or (name in CLIENT_NAMES and "." in app)


class Strongbox:
    """Kept in the operating system's own keychain. Each person, the owner included, has a box of
    their own, and it holds only what is theirs: a sign-in, a key they typed. The house box is
    separate.     It holds what is Gandalf's rather than any one person's, such as the client he signs
    in to Google as, and the key he searches the web with."""

    def __init__(self, owner: str = "", house=None):
        self.service = f"gandalf:{owner}" if owner else "gandalf"
        self.may_install = house is None and not owner  # only the owner's own Gandalf may be given a new client
        if house is not None:
            self.house = house
        elif owner:
            self.house = self
        else:
            vault = object.__new__(Strongbox)
            vault.service, vault.house, vault.may_install = HOUSE, vault, False
            self.house = vault
            self._to_the_house()

    def of(self, owner: str):
        return Strongbox(owner, self.house)

    def _to_the_house(self) -> None:
        """A house secret kept earlier in the owner's box belongs to the house. Move it, and forget it there."""
        for app, name in listed(self.service):
            if belongs_to_house(app, name) and (value := self.get(app, name)):
                self.house.put(app, name, value)
                self.forget(app, name)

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
