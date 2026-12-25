"""Prompt-cache capability table and how each mind routes the system prompt."""

from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from gandalf.minds.cache import (
    claude_system,
    for_model,
    gemini_messages,
    openai_messages,
)
from gandalf.minds.claude import ClaudeMind
from gandalf.minds.gpt import GptMind


class Answer(BaseModel):
    say: str


def test_the_table_routes_gpt_6_2_to_developer_and_5_x_to_instructions():
    sol = for_model("gpt-6.2-sol")
    assert sol is not None and sol.system_slot == "developer" and sol.min_prefix_tokens == 1024
    assert "instructions" in sol.notes.lower() or "developer" in sol.notes.lower()

    nano = for_model("gpt-5-nano")
    assert nano is not None and nano.system_slot == "instructions"
    assert for_model("gpt-5.4").system_slot == "instructions"

    packed = openai_messages("gpt-6.2-sol", "Be Gandalf.", "hi")
    assert "instructions" not in packed
    assert packed["input"][0]["role"] == "developer"
    assert packed["input"][0]["content"][0]["text"] == "Be Gandalf."
    assert packed["input"][1] == {"role": "user", "content": "hi"}

    legacy = openai_messages("gpt-5.4", "Be Gandalf.", "hi")
    assert legacy == {"instructions": "Be Gandalf.", "input": [{"role": "user", "content": "hi"}]}


def test_claude_marks_cache_control_on_the_system_block():
    opus = for_model("claude-opus-5-5")
    assert opus is not None and opus.opt_in == "cache_control" and opus.min_prefix_tokens == 512
    assert for_model("claude-sonnet-5-5").min_prefix_tokens == 512
    assert for_model("claude-haiku-5-5").min_prefix_tokens == 512
    assert for_model("claude-sonnet-5").min_prefix_tokens == 1024

    marked = claude_system("claude-opus-5-5", "Stay in character.")
    assert marked == [{"type": "text", "text": "Stay in character.", "cache_control": {"type": "ephemeral"}}]


def test_gemini_keeps_system_in_the_chat_prefix():
    flash = for_model("gemini-3.8-flash")
    pro = for_model("gemini-2.5-pro")
    assert flash is not None and flash.min_prefix_tokens == 4096 and flash.opt_in == "none_implicit"
    assert pro is not None and pro.min_prefix_tokens == 2048
    assert gemini_messages("gemini-2.5-pro", "sys", "user")[0] == {"role": "system", "content": "sys"}


async def test_gpt_mind_sends_developer_for_sol(monkeypatch):
    mind = GptMind("gpt-6.2-sol")

    async def parse(**sent):
        parse.sent = sent
        return SimpleNamespace(usage=SimpleNamespace(input_tokens=1, output_tokens=1),
                               model=sent["model"], status="completed", output_parsed=Answer(say="ok"))

    mind.client = SimpleNamespace(responses=SimpleNamespace(parse=parse))
    assert await mind.ask("System.", "User?", Answer) == Answer(say="ok")
    assert "instructions" not in parse.sent
    assert parse.sent["input"][0]["role"] == "developer"
    assert "reasoning" not in parse.sent


async def test_gpt_mind_sends_effort_when_asked(monkeypatch):
    monkeypatch.setenv("GANDALF_EFFORT", "medium")
    mind = GptMind("gpt-5.4-mini")

    async def parse(**sent):
        parse.sent = sent
        return SimpleNamespace(usage=SimpleNamespace(input_tokens=1, output_tokens=1),
                               model=sent["model"], status="completed", output_parsed=Answer(say="ok"))

    mind.client = SimpleNamespace(responses=SimpleNamespace(parse=parse))
    assert await mind.ask("System.", "User?", Answer) == Answer(say="ok")
    assert parse.sent["reasoning"] == {"effort": "medium"}


async def test_claude_mind_sends_cached_system(monkeypatch):
    mind = ClaudeMind("claude-opus-5-5")

    async def parse(**sent):
        parse.sent = sent
        return SimpleNamespace(
            usage=SimpleNamespace(input_tokens=10, output_tokens=1,
                                  cache_read_input_tokens=0, cache_creation_input_tokens=0),
            model=sent["model"], stop_reason="end_turn", parsed_output=Answer(say="ok"),
        )

    mind.client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse)))
    assert await mind.ask("System.", "User?", Answer) == Answer(say="ok")
    assert parse.sent["system"][0]["cache_control"] == {"type": "ephemeral"}
