from typing import Annotated

import pytest
from mcp import Client

from gandalf import native
from gandalf.gate import Doorkeeper, FixedGate

noted = []  # what the test rune below has written


@native.rune("write")
async def note_down(kit, text: Annotated[str, "what to note"]) -> str:
    """Write a note somewhere."""
    noted.append(text)
    return f"Noted {text}."


def test_each_native_rune_is_a_file_found_by_walking_the_folder():
    found = native.found()
    assert set(found["mithril"]) == {"seek", "connect", "cut"}
    seek = native.tool(found["mithril"]["seek"])
    assert seek.input_schema["required"] == ["word"] and seek.description.endswith("(read rune)")
    light = native.tool(found["fires"]["light"])
    assert light.input_schema["required"] == ["name", "when"]
    assert set(light.input_schema["properties"]) == {"name", "when", "spell", "remind", "health"}
    assert "written for that moment" in light.input_schema["properties"]["remind"]["description"]
    assert native.tool(note_down).input_schema["properties"] == {"text": {"type": "string", "description": "what to note"}}


def test_a_rune_must_say_what_kind_it_is():
    with pytest.raises(ValueError):
        native.rune("maybe")


@pytest.mark.parametrize("approved, outcome", [(True, ["milk"]), (False, [])])
async def test_the_harness_asks_before_a_write_rune_runs(home, monkeypatch, approved, outcome):
    noted.clear()
    monkeypatch.setattr(native, "found", lambda: {"notes": {"note_down": note_down}})
    door = Doorkeeper(FixedGate(approved))
    async with Client(native.serve("notes", native.Kit(home, door, None, None))) as thread:
        result = await thread.call_tool("note_down", {"text": "milk"})
    assert noted == outcome and result.is_error is not approved
    assert door.gate.asked == ['Approve this write?\nnotes.note_down {"text": "milk"}']
