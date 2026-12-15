"""The Strongbox's listing: the names of what a box keeps, read from the keychain's own listing. Never a value."""

from gandalf.strongbox import MemoryStrongbox, parse

LISTING = '''keychain: "/Users/someone/Library/Keychains/login.keychain-db"
version: 512
class: "genp"
attributes:
    "acct"<blob>="web/tavily_key"
    "svce"<blob>="gandalf"
keychain: "/Users/someone/Library/Keychains/login.keychain-db"
class: "genp"
attributes:
    "acct"<blob>="gmail/sign_in"
    "svce"<blob>="gandalf"
keychain: "/Users/someone/Library/Keychains/login.keychain-db"
class: "genp"
attributes:
    "acct"<blob>="other/thing"
    "svce"<blob>="gandalf:someone"
keychain: "/Users/someone/Library/Keychains/login.keychain-db"
class: "genp"
attributes:
    "acct"<blob>="mail-app"
    "svce"<blob>="gandalf"
'''


def test_the_listing_gives_the_app_and_name_of_each_secret_in_this_box_only():
    assert parse(LISTING, "gandalf") == [("gmail", "sign_in"), ("web", "tavily_key")]
    assert parse(LISTING, "gandalf:someone") == [("other", "thing")]


def test_a_memory_box_lists_its_names_and_never_the_value():
    box = MemoryStrongbox()
    box.put("web", "tavily_key", "value-that-must-not-show")
    assert box.names() == [("web", "tavily_key")]
    assert "value-that-must-not-show" not in repr(box.names())
