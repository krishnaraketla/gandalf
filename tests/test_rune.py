import pytest

from conftest import runes
from gandalf.engine.rune import Rune

GOOD = dict(name="peek", app="bookshelf", description="Look.", kind="read",
            targets={"title": ["h1"]}, steps=[{"do": "goto", "value": "/"}])


def test_the_scripted_runes_are_valid():
    assert set(runes("one")) == {"search_books", "open_book", "get_rating", "add_to_shelf", "rate_book"}


@pytest.mark.parametrize("change, complaint", [
    ({"name": "not a name"}, "plain identifier"),
    ({"steps": [{"do": "click", "target": "ghost"}]}, "targets used but not defined"),
    ({"steps": [{"do": "goto", "value": "/book/{id}"}]}, "inputs used but not defined"),
    ({"output": {"fields": {"x": {"target": "ghost"}}}}, "targets used but not defined"),
    ({"steps": [{"do": "dance"}]}, "do"),
])
def test_a_rune_that_does_not_hang_together_is_rejected(change, complaint):
    with pytest.raises(ValueError, match=complaint):
        Rune(**{**GOOD, **change})
