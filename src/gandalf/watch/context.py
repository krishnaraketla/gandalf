"""How full a model's context window is, and what fills it.

Occupancy is the latest call's whole input plus its output (docs/research/telemetry/01, section 5).
The split by part shares that input out by each part's share of the prompt's characters, so it costs
no extra call."""

# tokens a model can hold, by name prefix; a model not listed has no known window, so no gauge
# gpt-6.2-sol's 1.05M and DeepSeek's 1M were read 2026-12-17 from the model page and
# https://api-docs.deepseek.com/quick_start/pricing. deepseek-chat is not on that page, so it has no window.
# gpt-5.4's 1.05M, and gpt-5.4-mini and gpt-5.4-nano's 400k, were read 2026-12-23 from the OpenAI model pages.
WINDOWS = {"claude-opus-5-5": 1_000_000, "claude-sonnet-5-5": 1_000_000, "claude-haiku-5-5": 1_000_000,
           "claude-fable-5": 1_000_000, "gemini-2.5-pro": 1_048_576, "gemini-4-hydrogen": 1_048_576,
           "gpt-6.2-sol": 1_050_000, "gpt-5.4-mini": 400_000, "gpt-5.4-nano": 400_000, "gpt-5.4": 1_050_000,
           "deepseek-flash": 1_000_000, "deepseek-v4-pro": 1_000_000}


def window(model: str) -> int | None:
    name = next((name for name in sorted(WINDOWS, key=len, reverse=True) if model.startswith(name)), None)
    return WINDOWS[name] if name else None


def used(model: str, tokens: dict[str, int]) -> float | None:
    """The share of the window the latest call filled, 0 to 1."""
    size = window(model)
    return None if size is None else (tokens.get("input", 0) + tokens.get("output", 0)) / size


def filled(measured: dict | None) -> dict | None:
    """A kept context, with `used` filled in when the model now has a known window."""
    if not measured or "used" in measured or not measured.get("tokens") or not measured.get("model"):
        return measured
    share = used(measured["model"], {"input": int(measured["tokens"]), "output": 0})
    return {**measured, "used": share} if share is not None else measured


def split(parts: dict[str, int], input_tokens: int) -> dict[str, int]:
    """Each part's share of the input tokens, from its share of the characters."""
    total = sum(parts.values()) or 1
    return {name: round(input_tokens * chars / total) for name, chars in parts.items()}
