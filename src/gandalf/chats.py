"""Chats: each conversation kept as a file of everything said and done in it, so it can be shown
again and continued after a restart."""

import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

ID = r"[0-9a-f]{12}"
TITLE = 60  # the most characters of the first message a title keeps
SAID = {"say", "fire", "error"}  # what Gandalf tells the user, which makes a chat unread until it is looked at


class Chats:
    def __init__(self, root: Path):
        self.root = Path(root)

    def new(self, first: str) -> dict:
        """Starts a chat titled after its first message."""
        chat = {"id": secrets.token_hex(6), "title": " ".join(first.split())[:TITLE] or "New chat"}
        self.add(chat["id"], {"type": "title", "text": chat["title"]})
        self.seen(chat["id"])  # the user is looking at a chat they have just started
        return chat

    def add(self, chat: str, event: dict) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        with self._file(chat).open("a") as kept:
            kept.write(json.dumps({**event, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}) + "\n")

    def rename(self, chat: str, title: str) -> None:
        if self.has(chat) and (title := " ".join(title.split())[:TITLE]):
            self.add(chat, {"type": "title", "text": title})

    def seen(self, chat: str) -> None:
        """The user has looked at the chat: everything in it so far is read. Kept beside the chat, not in it."""
        if self.has(chat):
            self._seen_file(chat).write_text(str(len(self.read(chat))))

    def read(self, chat: str) -> list[dict]:
        """Everything in a chat, oldest first. An unknown chat is a KeyError."""
        if not self.has(chat):
            raise KeyError(chat)
        return [json.loads(line) for line in self._file(chat).read_text().splitlines()]

    def has(self, chat: str) -> bool:
        return bool(re.fullmatch(ID, chat or "")) and self._file(chat).exists()

    def all(self) -> list[dict]:
        """Every chat, the one most recently used first."""
        files = sorted(self.root.glob("*.jsonl"), key=lambda file: file.stat().st_mtime, reverse=True)
        return [{"id": file.stem, "title": self._title(file), "unread": self._unread(file),
                 "at": datetime.fromtimestamp(file.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")}
                for file in files]

    def _unread(self, file: Path) -> bool:
        """Gandalf said something after the user last looked at this chat. A chat kept before this was
        recorded has no record of being looked at, so it counts as read."""
        seen = self._seen_file(file.stem)
        if not seen.exists():
            return False
        kinds = [json.loads(line)["type"] for line in file.read_text().splitlines()]
        said = [index for index, kind in enumerate(kinds) if kind in SAID]
        return bool(said) and said[-1] >= int(seen.read_text())

    def _title(self, file: Path) -> str:
        """The latest title: a chat is titled after its first message until it is renamed."""
        titles = [line for line in file.read_text().splitlines() if line.startswith('{"type": "title"')]
        return json.loads(titles[-1])["text"]

    def _file(self, chat: str) -> Path:
        return self.root / f"{chat}.jsonl"

    def _seen_file(self, chat: str) -> Path:
        return self.root / f"{chat}.seen"
