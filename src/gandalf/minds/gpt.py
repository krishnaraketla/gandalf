from openai import AsyncOpenAI

from ..errors import MindFailed


class GptMind:
    """A hosted OpenAI model. The key comes from OPENAI_API_KEY."""

    def __init__(self, model: str):
        self.model, self.client = model, AsyncOpenAI()

    async def ask(self, system: str, prompt: str, shape):
        reply = await self.client.responses.parse(
            model=self.model, instructions=system, input=prompt,
            text_format=shape,  # the reply is constrained to this schema by the API itself
        )
        if reply.output_parsed is None:
            raise MindFailed(f"{self.model} gave no answer in the shape asked for (status {reply.status})")
        return reply.output_parsed
