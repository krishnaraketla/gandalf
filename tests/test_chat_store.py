import inspect

import pytest

from gandalf.chat_store import ChatStore, open_chats
from gandalf.chats import FileChats
from gandalf.home import Home
from gandalf.strongbox import MemoryStrongbox


def test_the_files_backend_is_the_default(tmp_path, monkeypatch):
    monkeypatch.delenv("GANDALF_CHATS", raising=False)
    store = open_chats(tmp_path)
    assert isinstance(store, FileChats) and isinstance(store, ChatStore)


def test_the_setting_picks_the_backend_and_home_uses_it(tmp_path, monkeypatch):
    monkeypatch.setenv("GANDALF_CHATS", "files")
    assert isinstance(open_chats(tmp_path), FileChats)
    assert isinstance(Home(tmp_path, MemoryStrongbox()).chats, FileChats)


def test_an_unknown_backend_stops_the_app_at_start(tmp_path, monkeypatch):
    monkeypatch.setenv("GANDALF_CHATS", "mongo")
    with pytest.raises(ValueError, match="GANDALF_CHATS must be one of files, not 'mongo'"):
        open_chats(tmp_path)


def test_the_files_backend_provides_every_method_of_the_contract():
    contract = {name for name, _ in inspect.getmembers(ChatStore, inspect.isfunction) if not name.startswith("_")}
    assert contract == {"new", "add", "rename", "delete", "search", "seen", "read", "messages", "has", "all"}
    assert all(callable(getattr(FileChats, name)) for name in contract)
