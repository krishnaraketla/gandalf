import os

import httpx
from pydantic import ValidationError

from .. import watch
from ..errors import MindFailed
from .wire import plain, wire


class OllamaMind:
    """A local model served by Ollama on this Mac: no key, no cost. Run `ollama serve` first.

    Ollama's own API is used, not its OpenAI-compatible one, because only it takes the context size per
    request and holds the reply to the shape's JSON schema. OLLAMA_CONTEXT_LENGTH sets the context; the
    default 12,288 is the most an 8 GB M1 keeps wholly on its GPU (measured 2026-12-20 with qwen3:4b-instruct).
    """

    URL = "http://localhost:11434/api/chat"

    def __init__(self, model: str):
        self.model, self.context = model, int(os.environ.get("OLLAMA_CONTEXT_LENGTH", 12_288))
        self.client = httpx.AsyncClient(timeout=600)  # a small Mac reads a long prompt slowly

    async def ask(self, system: str, prompt, shape):
        sent = {"model": self.model, "stream": False, "format": shape.model_json_schema(),
                "options": {"num_ctx": self.context},
                "messages": [{"role": "system", "content": system}, *wire(prompt, plain)]}  # no replayed tool calls
        with watch.model_call("ollama", self.model, system, prompt) as answered:
            try:
                reply = await self.client.post(self.URL, json=sent)
            except httpx.ConnectError as error:
                raise MindFailed("Ollama is not running: start it with `ollama serve`") from error
            body = reply.json()
            if reply.is_error:
                raise MindFailed(f"Ollama could not run {self.model}: {body.get('error', reply.status_code)}")
            answered(body, body.get("model", ""), body.get("done_reason", ""), body.get("message", {}).get("content", ""))
            try:
                return shape.model_validate_json(body["message"]["content"])
            except ValidationError as error:
                raise MindFailed(f"{self.model} gave no answer in the shape asked for: {error.errors()[0]['msg']}") from error
