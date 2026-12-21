"""Each provider's usage block in one shape, with OpenTelemetry's meanings (semconv-genai v0.1.0):
input counts every token sent, cached ones included; output counts every token written, reasoning included."""

NAMES = {
    "input": "gen_ai.usage.input_tokens",
    "output": "gen_ai.usage.output_tokens",
    "cache_read": "gen_ai.usage.cache_read.input_tokens",
    "cache_write": "gen_ai.usage.cache_write.input_tokens",
    "reasoning": "gen_ai.usage.reasoning.output_tokens",
}


def tokens(provider: str, usage) -> dict[str, int]:
    """Token counts by kind; empty when the reply carried no usage."""
    return {} if usage is None else READERS[provider](usage)


def count(owner, *path: str) -> int:
    """A number some levels down a usage block, or 0 where the provider left it out."""
    for name in path:
        owner = getattr(owner, name, None)
    return int(owner or 0)


def claude(usage) -> dict[str, int]:
    """Anthropic's input_tokens leaves out the cached tokens, so they are added back."""
    read, write = count(usage, "cache_read_input_tokens"), count(usage, "cache_creation_input_tokens")
    return {"input": count(usage, "input_tokens") + read + write, "output": count(usage, "output_tokens"),
            "cache_read": read, "cache_write": write}


def openai(usage) -> dict[str, int]:
    """The Responses API's input already includes the cached tokens."""
    return {"input": count(usage, "input_tokens"), "output": count(usage, "output_tokens"),
            "cache_read": count(usage, "input_tokens_details", "cached_tokens"),
            "reasoning": count(usage, "output_tokens_details", "reasoning_tokens")}


def deepseek(usage) -> dict[str, int]:
    """DeepSeek's chat completions name the cached part prompt_cache_hit_tokens."""
    return {"input": count(usage, "prompt_tokens"), "output": count(usage, "completion_tokens"),
            "cache_read": count(usage, "prompt_cache_hit_tokens"),
            "reasoning": count(usage, "completion_tokens_details", "reasoning_tokens")}


def gemini(usage) -> dict[str, int]:
    """Gemini's OpenAI-compatible usage: prompt_tokens already includes the cached tokens. Whether
    completion_tokens includes thinking is not stated in Google's docs, so reasoning is kept apart."""
    return {"input": count(usage, "prompt_tokens"), "output": count(usage, "completion_tokens"),
            "cache_read": count(usage, "prompt_tokens_details", "cached_tokens"),
            "reasoning": count(usage, "completion_tokens_details", "reasoning_tokens")}


def ollama(reply: dict) -> dict[str, int]:
    """Ollama counts on the reply itself. prompt_eval_count is the whole prompt; prompt_eval_cached_count is the part
    it still held from the last call (checked 2026-12-20: 19 tokens, then 20 with 13 cached for a one-word change)."""
    return {"input": int(reply.get("prompt_eval_count") or 0), "output": int(reply.get("eval_count") or 0),
            "cache_read": int(reply.get("prompt_eval_cached_count") or 0)}


READERS = {"anthropic": claude, "openai": openai, "deepseek": deepseek, "gcp.gemini": gemini, "ollama": ollama}
