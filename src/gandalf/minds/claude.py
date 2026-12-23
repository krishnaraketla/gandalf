from anthropic import AsyncAnthropic

from .. import watch
from ..errors import MindFailed
from .cache import claude_system
from .wire import CAST, claude, wire


class ClaudeMind:
    """A hosted Claude model. Credentials come from the environment (ANTHROPIC_API_KEY or `ant auth login`)."""

    def __init__(self, model: str):
        self.model, self.client = model, AsyncAnthropic()

    async def ask(self, system: str, prompt, shape):
        # Claude caches tools → system → messages only when cache_control marks the static prefix.
        with watch.model_call("anthropic", self.model, system, prompt) as answered:
            reply = await self.client.beta.messages.parse(
                model=self.model,
                max_tokens=16000,
                system=claude_system(self.model, system),
                messages=wire(prompt, claude),
                tools=[CAST], tool_choice={"type": "none"},  # past casts are shown as tool calls; none may be made
                output_format=shape,  # the reply is constrained to this schema by the API itself
                output_config={"effort": "high"},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",  # if a safety filter declines, the API retries on a fallback model
            )
            answered(reply.usage, reply.model, reply.stop_reason, reply.parsed_output)
            if reply.stop_reason == "refusal":
                raise MindFailed(f"{self.model} declined the request")
            if reply.parsed_output is None:
                raise MindFailed(f"{self.model} gave no answer in the shape asked for (stop: {reply.stop_reason})")
            return reply.parsed_output
