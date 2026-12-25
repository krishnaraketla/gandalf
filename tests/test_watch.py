import json
import sqlite3
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

from gandalf import watch
from gandalf.errors import MindFailed
from gandalf.minds.claude import ClaudeMind
from gandalf.titles import ask
from gandalf.watch import context, prices, store, usage

SECRET = "hunter2-never-kept"


class Answer(BaseModel):
    say: str


@pytest.fixture(scope="module", autouse=True)
def watching(tmp_path_factory):
    watch.start(tmp_path_factory.mktemp("unhomed"))
    yield
    watch.stop()


@pytest.fixture
def home(tmp_path):
    token = watch.here.set(tmp_path)
    yield tmp_path
    watch.here.reset(token)


def calls(home) -> list[dict]:
    db = sqlite3.connect(home / "telemetry.db")
    db.row_factory = sqlite3.Row
    return [dict(row) for row in db.execute("select * from model_calls")]


def claude_with(monkeypatch, reply=None, problem=None):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    mind = ClaudeMind("claude-opus-5-5")

    async def parse(**sent):
        if problem:
            raise problem
        return reply

    mind.client = SimpleNamespace(beta=SimpleNamespace(messages=SimpleNamespace(parse=parse)))
    return mind


def claude_usage(fresh=1000, read=0, write=0, output=200):
    return SimpleNamespace(input_tokens=fresh, cache_read_input_tokens=read,
                           cache_creation_input_tokens=write, output_tokens=output)


def test_anthropic_input_counts_the_cached_tokens_too():
    assert usage.tokens("anthropic", claude_usage(1000, 5000, 300, 200)) == {
        "input": 6300, "output": 200, "cache_read": 5000, "cache_write": 300}


def test_openai_and_deepseek_usage_land_in_the_same_shape():
    openai = SimpleNamespace(input_tokens=900, output_tokens=50, input_tokens_details=SimpleNamespace(cached_tokens=400),
                             output_tokens_details=SimpleNamespace(reasoning_tokens=20))
    deepseek = SimpleNamespace(prompt_tokens=900, completion_tokens=50, prompt_cache_hit_tokens=400)
    same = {"input": 900, "output": 50, "cache_read": 400}
    assert usage.tokens("openai", openai) == {**same, "reasoning": 20}
    assert usage.tokens("deepseek", deepseek) == {**same, "reasoning": 0}
    assert usage.tokens("openai", None) == {}


def test_cost_follows_the_price_of_each_kind_of_token():
    # Opus 5.5: $4 fresh, $20 out, $0.20 cache read, cache write 1.25 x $4, per million
    tokens = {"input": 1_000_000 + 2_000_000 + 400_000, "output": 100_000, "cache_read": 2_000_000, "cache_write": 400_000}
    assert prices.cost("claude-opus-5-5", tokens) == pytest.approx(4 + 0.4 + 2 + 2)
    assert prices.cost("a-model-with-no-price", tokens) is None
    assert prices.cost("gpt-6.2-sol", {"input": 100_000, "output": 100_000, "cache_read": 0}) == pytest.approx(1.2)
    assert prices.cost("gpt-6-luna", {"input": 100_000, "output": 100_000, "cache_read": 0}) == pytest.approx(1.2)
    # gpt-5-nano: $0.05 fresh, $0.40 out, $0.005 cache read per million (official list)
    assert prices.cost("gpt-5-nano", {"input": 1_000_000, "output": 1_000_000, "cache_read": 0}) == pytest.approx(0.45)
    assert prices.cost("gpt-5-nano", {"input": 1_000_000, "output": 0, "cache_read": 800_000}) == pytest.approx(0.05 * 0.2 + 0.005 * 0.8)
    # gpt-5.4: $2.50 fresh, $15 out, $0.25 cache read; long rate past 272k
    assert prices.cost("gpt-5.4", {"input": 100_000, "output": 100_000, "cache_read": 0}) == pytest.approx(1.75)
    assert prices.cost("gpt-5.4", {"input": 272_001, "output": 1_000_000}) == pytest.approx(272_001 * 5 / 1e6 + 22.5)
    # mini and nano must not inherit gpt-5.4 by prefix
    assert prices.cost("gpt-5.4-mini", {"input": 1_000_000, "output": 1_000_000, "cache_read": 0}) == pytest.approx(5.25)
    assert prices.cost("gpt-5.4-nano", {"input": 1_000_000, "output": 1_000_000, "cache_read": 0}) == pytest.approx(1.45)
    # past 272k tokens, input doubles and output is 1.5 times
    assert prices.cost("gpt-6.2-sol", {"input": 272_001, "output": 1_000_000}) == pytest.approx(272_001 * 4 / 1e6 + 15)
    assert prices.cost("gpt-6-luna", {"input": 272_001, "output": 1_000_000}) == pytest.approx(272_001 * 4 / 1e6 + 15)
    assert prices.cost("deepseek-flash", {"input": 1_000_000, "output": 0, "cache_read": 800_000}) == pytest.approx(0.0648)
    assert prices.cost("deepseek-chat", {"input": 1_000_000, "output": 1}) is None  # not on DeepSeek's pricing page
    # gemini-3.1-pro-preview: $2 fresh, $12 out, $0.20 cache read; long rate past 200k
    assert prices.cost("gemini-3.1-pro-preview", {"input": 100_000, "output": 100_000, "cache_read": 0}) == pytest.approx(1.4)
    assert prices.cost("gemini-3.1-pro-preview", {"input": 100_000, "output": 0, "cache_read": 80_000}) == pytest.approx(2 * 0.02 + 0.2 * 0.08)
    assert prices.cost("gemini-3.1-pro-preview", {"input": 200_001, "output": 1_000_000}) == pytest.approx(200_001 * 4 / 1e6 + 18)
    # gemini-4-hydrogen: $1.50 fresh, $7.50 out, $0.075 cache read per million
    assert prices.cost("gemini-4-hydrogen", {"input": 1_000_000, "output": 1_000_000, "cache_read": 0}) == pytest.approx(9)
    assert prices.cost("gemini-4-hydrogen", {"input": 1_000_000, "output": 0, "cache_read": 800_000}) == pytest.approx(1.5 * 0.2 + 0.075 * 0.8)


async def test_a_model_call_is_kept_with_its_tokens_cost_and_the_model_that_answered(monkeypatch, home):
    reply = SimpleNamespace(usage=claude_usage(1000, 0, 0, 200), model="claude-sonnet-5-5", stop_reason="end_turn",
                            parsed_output=Answer(say="hi"))
    mind = claude_with(monkeypatch, reply)
    assert await mind.ask(f"system {SECRET}", f"prompt {SECRET}", Answer) == Answer(say="hi")
    [call] = calls(home)
    assert call["provider"] == "anthropic" and call["model"] == "claude-sonnet-5-5"  # a fallback answered
    assert (call["input"], call["output"], call["finish"], call["ok"]) == (1000, 200, "end_turn", 1)
    assert call["cost"] == pytest.approx((1000 * 2 + 200 * 10) / 1e6)  # priced at the model that answered
    assert call["ms"] >= 0


async def test_no_prompt_reply_or_secret_reaches_the_store(monkeypatch, home):
    reply = SimpleNamespace(usage=claude_usage(), model="claude-opus-5-5", stop_reason="end_turn",
                            parsed_output=Answer(say=SECRET))
    await claude_with(monkeypatch, reply).ask(SECRET, SECRET, Answer)
    with pytest.raises(RuntimeError):
        await claude_with(monkeypatch, problem=RuntimeError(SECRET)).ask(SECRET, SECRET, Answer)
    kept = b"".join(path.read_bytes() for path in home.glob("telemetry.db*"))
    assert len(calls(home)) == 2 and SECRET.encode() not in kept


async def test_keeping_content_writes_the_prompt_and_the_reply(monkeypatch, home):
    store.drop_content = False
    try:
        reply = SimpleNamespace(usage=claude_usage(), model="claude-opus-5-5", stop_reason="end_turn",
                                parsed_output=Answer(say=SECRET))
        await claude_with(monkeypatch, reply).ask(f"system {SECRET}", f"prompt {SECRET}", Answer)
        kept = b"".join(path.read_bytes() for path in home.glob("telemetry.db*"))
        assert SECRET.encode() in kept
        [span] = sqlite3.connect(home / "telemetry.db").execute("select attributes from spans")
        attributes = json.loads(span[0])
        assert attributes["gandalf.content.system"] == f"system {SECRET}"
        assert attributes["gandalf.content.prompt"] == f"prompt {SECRET}"
        assert SECRET in attributes["gandalf.content.reply"]
    finally:
        store.drop_content = True


async def test_a_failed_call_is_kept_as_failed_with_the_kind_of_failure(monkeypatch, home):
    refused = SimpleNamespace(usage=claude_usage(), model="claude-opus-5-5", stop_reason="refusal", parsed_output=None)
    with pytest.raises(MindFailed):
        await claude_with(monkeypatch, refused).ask("s", "p", Answer)
    [call] = calls(home)
    assert (call["ok"], call["error"], call["finish"], call["input"]) == (0, "MindFailed", "refusal", 1000)


async def test_the_context_gauge_and_what_fills_it_come_from_the_latest_call(monkeypatch, home):
    reply = SimpleNamespace(usage=claude_usage(fresh=1000, read=9000, write=0, output=500), model="claude-opus-5-5",
                            stop_reason="end_turn", parsed_output=Answer(say="hi"))
    token = watch.parts.set({"soul": 100, "runes": 300, "talk": 600})
    try:
        await claude_with(monkeypatch, reply).ask("s", "p", Answer)
    finally:
        watch.parts.reset(token)
    measured = watch.latest.get()
    assert measured["used"] == pytest.approx(10_500 / 1_000_000)  # all input plus output, over a 1M window
    assert measured["parts"] == {"soul": 1000, "runes": 3000, "talk": 6000}  # 10,000 input tokens shared by characters
    assert context.window("gpt-6.2-sol") == 1_050_000
    assert context.window("gpt-5.4") == 1_050_000
    assert context.window("gpt-5.4-nano-2026-03-17") == 400_000
    assert context.window("deepseek-flash") == 1_000_000
    assert context.window("deepseek-chat") is None
    assert context.filled({"model": "gpt-5.4-nano-2026-03-17", "tokens": 4000})["used"] == pytest.approx(0.01)


async def test_a_model_call_records_who_asked_for_it(monkeypatch, home):
    reply = SimpleNamespace(usage=claude_usage(), model="claude-opus-5-5", stop_reason="end_turn",
                            parsed_output=Answer(say="hi"))
    asked = watch.caller.set("title")
    try:
        await claude_with(monkeypatch, reply).ask("s", "p", Answer)
    finally:
        watch.caller.reset(asked)
    assert calls(home)[0]["caller"] == "title"


async def test_naming_a_chat_asks_as_a_title():
    seen = []

    class Mind:
        async def ask(self, system, prompt, shape):
            seen.append(watch.caller.get())
            return shape(title="Tea notes")

    assert await ask(lambda: Mind(), "how do I take my tea") == "Tea notes"
    assert seen == ["title"]
