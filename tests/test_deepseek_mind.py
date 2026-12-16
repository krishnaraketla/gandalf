from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from gandalf.errors import MindFailed
from gandalf.minds import summon
from gandalf.minds.deepseek import DeepSeekMind


class Answer(BaseModel):
    say: str


def fake_reply(content):
    async def create(**kwargs):
        create.sent = kwargs
        usage = SimpleNamespace(prompt_tokens=10, completion_tokens=5, prompt_cache_hit_tokens=0)
        choice = SimpleNamespace(message=SimpleNamespace(content=content), finish_reason="stop")
        return SimpleNamespace(choices=[choice], usage=usage, model=kwargs["model"])
    return create


def mind_with(monkeypatch, content):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    mind = DeepSeekMind("deepseek-chat")
    mind.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=fake_reply(content))))
    return mind


async def test_the_answer_is_the_shape_parsed_from_json_mode(monkeypatch):
    mind = mind_with(monkeypatch, '{"say": "Hello"}')
    answer = await mind.ask("Be brief.", "hi", Answer)
    assert answer == Answer(say="Hello")
    sent = mind.client.chat.completions.create.sent
    assert sent["response_format"] == {"type": "json_object"} and sent["model"] == "deepseek-chat"
    assert '"say"' in sent["messages"][0]["content"]  # the schema is in the instructions


async def test_a_reply_outside_the_shape_is_refused_not_guessed(monkeypatch):
    mind = mind_with(monkeypatch, '{"words": "Hello"}')
    with pytest.raises(MindFailed, match="shape"):
        await mind.ask("Be brief.", "hi", Answer)


def test_gandalf_mind_deepseek_selects_the_deepseek_mind(monkeypatch):
    monkeypatch.setenv("GANDALF_MIND", "deepseek")
    monkeypatch.delenv("GANDALF_MODEL", raising=False)
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    mind = summon()
    assert isinstance(mind, DeepSeekMind) and mind.model == "deepseek-chat"
