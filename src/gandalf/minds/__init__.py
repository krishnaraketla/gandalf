"""Minds: the one door every model call goes through. Which mind answers is configuration, not architecture.

GANDALF_MIND picks the provider (claude, openai, deepseek, gemini or ollama, a local model) and GANDALF_MODEL the
model. With neither set, OpenAI is used when OPENAI_API_KEY is present, otherwise Claude.
"""

import os

from .mind import Mind

DEFAULT_MODEL = {"claude": "claude-opus-5-5", "openai": "gpt-6.2-sol", "deepseek": "deepseek-chat", "gemini": "gemini-2.5-pro",
                 "ollama": "qwen3:4b-instruct"}


def summon() -> Mind:
    provider = os.environ.get("GANDALF_MIND") or ("openai" if os.environ.get("OPENAI_API_KEY") else "claude")
    model = os.environ.get("GANDALF_MODEL", DEFAULT_MODEL[provider])
    if provider == "openai":
        from .gpt import GptMind

        return GptMind(model)
    if provider == "deepseek":
        from .deepseek import DeepSeekMind

        return DeepSeekMind(model)
    if provider == "gemini":
        from .gemini import GeminiMind

        return GeminiMind(model)
    if provider == "ollama":
        from .ollama import OllamaMind

        return OllamaMind(model)
    from .claude import ClaudeMind

    return ClaudeMind(model)
