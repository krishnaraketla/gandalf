import os

from openai import AsyncOpenAI

from .. import watch
from ..errors import MindFailed
from .cache import gemini_messages


class GeminiMind:
    """A hosted Gemini model, through Google's OpenAI-compatible API, so no SDK of its own is needed.
    The key comes from GEMINI_API_KEY. The reply is held to the shape by the API's structured output."""

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

    def __init__(self, model: str):
        self.model = model
        self.client = AsyncOpenAI(api_key=os.environ.get("GEMINI_API_KEY"), base_url=self.BASE_URL)

    async def ask(self, system: str, prompt, shape):
        # system role → systemInstruction; Gemini includes it in the implicitly cached prefix.
        with watch.model_call("gcp.gemini", self.model, system, prompt) as answered:
            reply = await self.client.chat.completions.parse(
                model=self.model,
                messages=gemini_messages(self.model, system, prompt),
                response_format=shape,  # the reply is constrained to this schema by the API itself
                reasoning_effort="low",
            )
            choice = reply.choices[0]
            answered(reply.usage, reply.model, choice.finish_reason, choice.message.parsed)
            if choice.message.parsed is None:
                raise MindFailed(f"{self.model} gave no answer in the shape asked for (finish: {choice.finish_reason})")
            return choice.message.parsed
