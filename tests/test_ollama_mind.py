import json
import sqlite3

import httpx
import pytest
from pydantic import BaseModel

from gandalf import watch
from gandalf.errors import MindFailed
from gandalf.minds import summon
from gandalf.minds.mind import Message
from gandalf.minds.ollama import OllamaMind


class Answer(BaseModel):
    say: str


def mind_with(status=200, content='{"say": "Hello"}', **reply):
    """An Ollama mind whose server is a fake that keeps what it was sent."""
    mind = OllamaMind("qwen3:4b-instruct")

    def serve(request):
        serve.sent = json.loads(request.content)
        body = {"model": "qwen3:4b-instruct", "message": {"role": "assistant", "content": content},
                "done_reason": "stop", "prompt_eval_count": 900, "prompt_eval_cached_count": 600, "eval_count": 12, **reply}
        return httpx.Response(status, json=body)

    mind.client = httpx.AsyncClient(transport=httpx.MockTransport(serve))
    return mind, serve


async def test_the_answer_is_held_to_the_shape_with_the_context_asked_for(monkeypatch):
    monkeypatch.setenv("OLLAMA_CONTEXT_LENGTH", "8192")
    mind, server = mind_with()
    assert await mind.ask("Be brief.", "hi", Answer) == Answer(say="Hello")
    sent = server.sent
    assert sent["format"] == Answer.model_json_schema() and sent["options"] == {"num_ctx": 8192}
    assert sent["messages"] == [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "hi"}]


async def test_a_past_cast_is_replayed_as_a_move_and_a_message():
    mind, server = mind_with()
    await mind.ask("s", [Message("user", "find it"), Message("outside", "found", cast={"rune": "search"})], Answer)
    assert server.sent["messages"][2:] == [{"role": "assistant", "content": '{"move": {"rune": "search"}}'},
                                           {"role": "user", "content": "found"}]


async def test_no_answer_in_the_shape_is_refused_not_guessed():
    with pytest.raises(MindFailed, match="shape"):
        await mind_with(content='{"words": "Hello"}')[0].ask("s", "p", Answer)


async def test_a_model_not_pulled_says_so():
    with pytest.raises(MindFailed, match="model 'x' not found"):
        await mind_with(status=404, error="model 'x' not found")[0].ask("s", "p", Answer)


async def test_ollama_not_running_says_how_to_start_it():
    mind = OllamaMind("qwen3:4b-instruct")

    def refuse(request):
        raise httpx.ConnectError("refused")

    mind.client = httpx.AsyncClient(transport=httpx.MockTransport(refuse))
    with pytest.raises(MindFailed, match="ollama serve"):
        await mind.ask("s", "p", Answer)


def test_gandalf_mind_ollama_selects_the_local_mind(monkeypatch):
    monkeypatch.setenv("GANDALF_MIND", "ollama")
    monkeypatch.delenv("GANDALF_MODEL", raising=False)
    monkeypatch.delenv("OLLAMA_CONTEXT_LENGTH", raising=False)
    mind = summon()
    assert isinstance(mind, OllamaMind) and (mind.model, mind.context) == ("qwen3:4b-instruct", 12_288)


async def test_a_local_call_is_measured_with_its_cached_input_and_costs_nothing(tmp_path):
    watch.start(tmp_path)
    try:
        await mind_with()[0].ask("s", "p", Answer)
    finally:
        watch.stop()
    [(provider, model, input, output, cache_read, cost)] = sqlite3.connect(tmp_path / "telemetry.db").execute(
        "select provider, model, input, output, cache_read, cost from model_calls")
    assert (provider, model, input, output, cache_read, cost) == ("ollama", "qwen3:4b-instruct", 900, 12, 600, None)
