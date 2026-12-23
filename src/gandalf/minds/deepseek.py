import json
import os

from pydantic import ValidationError

from .. import watch
from ..errors import MindFailed
from .wire import chat, wire


class DeepSeekMind:
    """A hosted DeepSeek model, through its OpenAI-compatible API. The key comes from DEEPSEEK_API_KEY.

    DeepSeek has no schema-enforced output, so the shape's JSON schema goes in the instructions and the
    reply (JSON mode) is validated against the shape. A reply that does not fit raises MindFailed, never a guess.
    """

    BASE_URL = "https://api.deepseek.com"

    def __init__(self, model: str):
        from openai import AsyncOpenAI

        self.model = model
        self.client = AsyncOpenAI(api_key=os.environ.get("DEEPSEEK_API_KEY"), base_url=self.BASE_URL)

    async def ask(self, system: str, prompt, shape):
        instructions = (f"{system}\n\nReply with one JSON object only, matching this JSON schema:\n"
                        f"{json.dumps(shape.model_json_schema())}")
        with watch.model_call("deepseek", self.model, system, prompt) as answered:
            reply = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": instructions}, *wire(prompt, chat)],
                response_format={"type": "json_object"},
            )
            text = reply.choices[0].message.content or ""
            answered(reply.usage, reply.model, reply.choices[0].finish_reason, text)
            try:
                return shape.model_validate_json(text)
            except ValidationError as error:
                raise MindFailed(f"{self.model} gave no answer in the shape asked for: {error.errors()[0]['msg']}") from error
