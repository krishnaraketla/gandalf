import pytest
from pydantic import ValidationError

from gandalf.agent.moves import Cast, Reply, Say, as_dict, typed
from gandalf.engine.draft import Forged


def test_a_reply_is_exactly_one_move():
    reply = Reply.model_validate_json('{"move": {"say": "Done."}}')
    assert reply.move == Say(say="Done.") and reply.next_steps == ""
    assert Reply.model_validate_json('{"move": {"say": "Searching."}, "next_steps": "Cast web.search"}').next_steps == "Cast web.search"
    with pytest.raises(ValidationError):
        Reply.model_validate_json('{"move": {"say": "Done.", "grow": "x"}}')
    with pytest.raises(ValidationError):
        Reply.model_validate_json('{"move": {"cast": "a.b", "inputs": {"q": "x"}}}')  # inputs must be name/value pairs


def test_a_cast_becomes_the_mapping_the_loop_reads():
    move = Cast.model_validate({"cast": "bookshelf.search_books", "inputs": [{"name": "query", "value": "Dune"}]})
    assert as_dict(move) == {"cast": "bookshelf.search_books", "inputs": {"query": "Dune"}}


def test_numbers_and_flags_come_back_typed_from_the_rune_schema():
    schema = {"properties": {"id": {"type": "integer"}, "open": {"type": "boolean"}, "name": {"type": "string"}}}
    assert typed(schema, {"id": "2", "open": "true", "name": "2"}) == {"id": 2, "open": True, "name": "2"}
    assert typed(schema, {"id": "two"}) == {"id": "two"}  # not a number: the rune's own check reports it


def test_both_providers_accept_the_reply_schema():
    from anthropic.lib._parse._transform import transform_schema
    from openai.lib._pydantic import to_strict_json_schema

    transform_schema(Reply.model_json_schema())
    transform_schema(Forged.model_json_schema())
    to_strict_json_schema(Reply)
    to_strict_json_schema(Forged)
