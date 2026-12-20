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
    assert contract == {"new", "add", "rename", "delete", "pin", "search", "seen", "read", "messages", "has", "seal", "all"}
    assert all(callable(getattr(FileChats, name)) for name in contract)


def test_a_chat_is_pinned_until_unpinned_or_deleted_and_an_unknown_one_is_left_alone(tmp_path):
    chats = FileChats(tmp_path)
    chat = chats.new()["id"]
    pinned = lambda: [row["pinned"] for row in chats.all()]
    assert pinned() == [False]
    chats.pin(chat, True)
    assert pinned() == [True]
    chats.pin(chat, False)
    assert pinned() == [False]
    chats.pin("0" * 12, True)  # not a chat: nothing is made
    assert not (tmp_path / f"{'0' * 12}.pinned").exists()
    chats.pin(chat, True)
    chats.delete(chat)
    assert not (tmp_path / f"{chat}.pinned").exists()


def test_a_chat_keeps_one_seal_and_another_chat_gets_its_own(tmp_path):
    chats = FileChats(tmp_path)
    chat, other = chats.new()["id"], chats.new()["id"]
    code = chats.seal(chat)
    assert chats.seal(chat) == code and chats.seal(other) != code
    chats.delete(chat)
    assert not (tmp_path / f"{chat}.seal").exists()
