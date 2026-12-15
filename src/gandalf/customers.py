"""Customers: each has a home of their own inside the owner's, a Strong Box of their own, and a key
that opens their chat. Only the key's fingerprint is kept."""

import hashlib
import hmac
import re
import secrets

from .home import Home
from .names import PLAIN


def mark(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


class Customers:
    def __init__(self, house: Home):
        self.house, self.root = house, house.root / "customers"

    def names(self) -> list[str]:
        return sorted(path.name for path in self.root.glob("*") if path.is_dir())

    def home(self, name: str = "") -> Home:
        """A customer's home. With no name, the owner's own."""
        return Home(self.root / name, self.house.strongbox.of(name)) if name else self.house

    def key(self, name: str = "") -> str:
        """A fresh key for this home, made if it is new. Any earlier key stops working."""
        if name and not re.fullmatch(PLAIN, name):
            raise ValueError(f"{name!r} is not a plain name: lowercase letters, digits and _")
        root = self.home(name).root
        root.mkdir(parents=True, exist_ok=True)
        (root / "key").write_text(mark(key := secrets.token_urlsafe(32)))
        return key

    def enter(self, key: str) -> tuple[str, Home] | None:
        """Whose home a key opens, by name. With no good key: the owner's, while there are no customers."""
        for name in ("", *self.names()):
            kept = self.home(name).root / "key"
            if kept.exists() and hmac.compare_digest(kept.read_text(), mark(key)):
                return name, self.home(name)
        return None if self.names() else ("", self.house)
