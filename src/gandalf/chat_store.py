"""Where the chats live. Every caller (the web app, the unattended fires, the chat runes) reaches them through
the ChatStore contract, so a different store changes one backend and nothing else. GANDALF_CHATS picks the
backend when the app starts; files is the only one today."""

import os
from pathlib import Path
from typing import Protocol, runtime_checkable

from .chats import FileChats

DEFAULT = "files"
BACKENDS = {"files": FileChats}


@runtime_checkable
class ChatStore(Protocol):
    """The chats as every caller sees them. A backend provides exactly these methods."""

    def new(self) -> dict: ...
    def add(self, chat: str, event: dict) -> None: ...
    def rename(self, chat: str, title: str) -> None: ...
    def delete(self, chat: str) -> None: ...
    def pin(self, chat: str, on: bool) -> None: ...
    def search(self, words: str) -> list[dict]: ...
    def seen(self, chat: str) -> None: ...
    def read(self, chat: str) -> list[dict]: ...
    def messages(self, chat: str) -> list[dict]: ...
    def has(self, chat: str) -> bool: ...
    def all(self) -> list[dict]: ...


def open_chats(root: Path, kind: str | None = None) -> ChatStore:
    """The chats kept under root, by the backend GANDALF_CHATS names (files when it is not set)."""
    kind = kind or os.environ.get("GANDALF_CHATS") or DEFAULT
    if kind not in BACKENDS:
        raise ValueError(f"GANDALF_CHATS must be one of {', '.join(BACKENDS)}, not {kind!r}")
    return BACKENDS[kind](root)
