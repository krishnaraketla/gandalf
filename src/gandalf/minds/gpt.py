from openai import AsyncOpenAI

from .. import watch
from ..errors import MindFailed
from .cache import openai_messages


class GptMind:
    """A hosted OpenAI model. The key comes from OPENAI_API_KEY."""

    def __init__(self, model: str):
        self.model, self.client = model, AsyncOpenAI()

    async def ask(self, system: str, prompt, shape):
        # GPT-6.2+ never caches top-level `instructions` — the table routes those to a developer message.
        routed = openai_messages(self.model, system, prompt)
        with watch.model_call("openai", self.model) as answered:
            reply = await self.client.responses.parse(
                model=self.model, text_format=shape,  # shape constrained by the API itself
                reasoning={"effort": "low"},
                **routed,
            )
            answered(reply.usage, reply.model, reply.status)
            if reply.output_parsed is None:
                raise MindFailed(f"{self.model} gave no answer in the shape asked for (status {reply.status})")
            return reply.output_parsed
