import sqlite3
from datetime import date
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from gandalf import watch
from gandalf.errors import MindFailed
from gandalf.minds import summon
from gandalf.minds.gemini import GeminiMind
from gandalf.watch import prices


class Answer(BaseModel):
    say: str


def mind_with(monkeypatch, parsed, finish="stop"):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    mind = GeminiMind("gemini-2.5-pro")
    usage = SimpleNamespace(prompt_tokens=10_000, completion_tokens=400,
                            prompt_tokens_details=SimpleNamespace(cached_tokens=8_000))

    async def parse(**sent):
        parse.sent = sent
        choice = SimpleNamespace(message=SimpleNamespace(parsed=parsed), finish_reason=finish)
        return SimpleNamespace(choices=[choice], usage=usage, model=sent["model"])

    mind.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(parse=parse)))
    return mind


async def test_the_answer_is_held_to_the_shape_by_the_api(monkeypatch):
    mind = mind_with(monkeypatch, Answer(say="Hello"))
    assert await mind.ask("Be brief.", "hi", Answer) == Answer(say="Hello")
    sent = mind.client.chat.completions.parse.sent
    assert sent["response_format"] is Answer and sent["model"] == "gemini-2.5-pro"
    assert sent["messages"][0] == {"role": "system", "content": "Be brief."}
    assert str(GeminiMind("gemini-2.5-pro").client.base_url).startswith("https://generativelanguage.googleapis.com/")


async def test_no_answer_in_the_shape_is_refused_not_guessed(monkeypatch):
    with pytest.raises(MindFailed, match="shape"):
        await mind_with(monkeypatch, None, finish="length").ask("s", "p", Answer)


def test_gandalf_mind_gemini_selects_the_gemini_mind(monkeypatch):
    monkeypatch.setenv("GANDALF_MIND", "gemini")
    monkeypatch.delenv("GANDALF_MODEL", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    mind = summon()
    assert isinstance(mind, GeminiMind) and mind.model == "gemini-2.5-pro"


async def test_a_gemini_call_is_measured_and_priced(monkeypatch, tmp_path):
    watch.start(tmp_path)
    try:
        await mind_with(monkeypatch, Answer(say="hi")).ask("s", "p", Answer)
    finally:
        watch.stop()
    [(provider, model, input, cache_read, cost)] = sqlite3.connect(tmp_path / "telemetry.db").execute(
        "select provider, model, input, cache_read, cost from model_calls")
    assert (provider, model, input, cache_read) == ("gcp.gemini", "gemini-2.5-pro", 10_000, 8_000)
    assert cost == pytest.approx((2_000 * 1.25 + 8_000 * 0.125 + 400 * 10) / 1e6)


def test_a_flash_price_doubles_on_the_day_it_changes(monkeypatch):
    tokens = {"input": 1_000_000, "output": 0}
    assert prices.cost("gemini-3.7-flash", tokens) == pytest.approx(0.75 if date.today() < date(2027, 1, 1) else 1.50)

    class Later(date):
        @classmethod
        def today(cls):
            return date(2027, 1, 2)

    monkeypatch.setattr(prices, "date", Later)
    assert prices.cost("gemini-3.7-flash", tokens) == pytest.approx(1.50)
