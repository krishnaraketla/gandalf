"""Chats: each conversation kept as a file of everything said and done in it, so it can be shown
again and continued after a restart."""

import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

ID = r"[0-9a-f]{12}"
TITLE = 60  # the most characters a title keeps
NEAR = 50   # how much is shown each side of the words a search found
SAID = {"say", "fire", "error", "done"}  # what Gandalf tells the user, which makes a chat unread until it is looked at


class FileChats:
    """The files backend: one <id>.jsonl per chat, with a .seen marker beside it. chat_store.py says what every backend does."""

    def __init__(self, root: Path):
        self.root = Path(root)

    def new(self) -> dict:
        """Starts a chat called New chat, until a model names it from its first message."""
        chat = {"id": secrets.token_hex(6), "title": "New chat"}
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

    def delete(self, chat: str) -> None:
        """Forgets a chat, when it was last looked at, whether it was pinned, and its seal."""
        if self.has(chat):
            self._file(chat).unlink()
            self._seen_file(chat).unlink(missing_ok=True)
            self._pinned_file(chat).unlink(missing_ok=True)
            self._seal_file(chat).unlink(missing_ok=True)

    def pin(self, chat: str, on: bool) -> None:
        """Keeps a chat in the sidebar's Pinned section, or lets it go back to its day. Kept beside the chat, not in it."""
        if self.has(chat):
            if on:
                self._pinned_file(chat).touch()
            else:
                self._pinned_file(chat).unlink(missing_ok=True)

    def search(self, words: str) -> list[dict]:
        """The chats where the user or Gandalf said the words, newest first, each with the place it was said."""
        found, low = [], words.lower()
        for chat in self.all():
            said = (str(event.get("text", "")) for event in self.read(chat["id"]) if event["type"] in ("user", "say"))
            if text := next((text for text in said if low in text.lower()), ""):
                at = text.lower().index(low)
                found.append({**chat, "said": " ".join(text[max(0, at - NEAR):at + len(words) + NEAR].split())})
        return found

    def seen(self, chat: str) -> None:
        """The user has looked at the chat: everything in it so far is read. Kept beside the chat, not in it."""
        if self.has(chat):
            self._seen_file(chat).write_text(str(len(self.read(chat))))

    def read(self, chat: str) -> list[dict]:
        """Everything in a chat, oldest first. An unknown chat is a KeyError."""
        if not self.has(chat):
            raise KeyError(chat)
        return [json.loads(line) for line in self._file(chat).read_text().splitlines()]

    def messages(self, chat: str) -> list[dict]:
        """What was said in a chat, oldest first: the user's words and Gandalf's replies, nothing else."""
        return [event for event in self.read(chat) if event["type"] in ("user", "say")]

    def has(self, chat: str) -> bool:
        return bool(re.fullmatch(ID, chat or "")) and self._file(chat).exists()

    def seal(self, chat: str) -> str:
        """This chat's code, made once and kept beside the chat. Later turns reuse it."""
        if not self.has(chat):
            raise KeyError(chat)
        path = self._seal_file(chat)
        kept = path.read_text().strip() if path.exists() else ""
        if re.fullmatch(r"[0-9a-f]{8}", kept):
            return kept
        code = secrets.token_hex(4)
        path.write_text(code)
        return code

    def all(self) -> list[dict]:
        """Every chat, the one most recently used first."""
        files = sorted(self.root.glob("*.jsonl"), key=lambda file: file.stat().st_mtime, reverse=True)
        return [{"id": file.stem, "title": self._title(file), "unread": self._unread(file), "pinned": self._pinned_file(file.stem).exists(),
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

    def _pinned_file(self, chat: str) -> Path:
        return self.root / f"{chat}.pinned"

    def _seal_file(self, chat: str) -> Path:
        return self.root / f"{chat}.seal"
