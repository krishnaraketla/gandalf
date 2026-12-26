"""Where Gandalf keeps everything, under one folder."""

import os
from pathlib import Path

from .chat_store import open_chats
from .chronicle import Chronicle
from .grimoire import Grimoire
from .horizon import Horizon
from .mithril.outside import Threads
from .seeing_stone import Record
from .soul import Soul
from .spellbook import Spellbook
from .strongbox import Strongbox


class Home:
    def __init__(self, root: Path, strongbox=None):
        self.root = root = Path(root)
        self.grimoire, self.record = Grimoire(root / "grimoire"), Record(root / "record.jsonl")
        self.chronicle, self.spellbook = Chronicle(root / "chronicle"), Spellbook(root / "spellbook")
        self.horizon = Horizon(root / "horizon")
        self.threads, self.profiles, self.strongbox = Threads(root / "threads"), root / "profiles", strongbox or Strongbox()
        self.chats, self.soul = open_chats(root / "chats"), Soul(root / "soul.md")
        self.workspace = root / "workspace"  # Gandalf's own folder: the files and shell runes work only in here


home = Home(os.environ.get("GANDALF_HOME", "gandalf-home"))


def personal_home(root: Path) -> bool:
    """A home a person chats in. Eval sweeps and temporary test homes are left out, so they get no scheduler."""
    path = str(Path(root).resolve())
    return "/evals/" not in path and not path.startswith("/tmp/") and "/gandalf-push-home" not in path
