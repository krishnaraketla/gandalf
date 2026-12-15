"""The Strongbox: where secrets live. The mind, the chat and the Seeing-stone Record never see inside."""

from contextlib import suppress

import keyring
from keyring.errors import PasswordDeleteError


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
