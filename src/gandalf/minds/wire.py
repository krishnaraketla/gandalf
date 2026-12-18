"""A conversation as each provider reads it. Every message goes in the role of who said it, and a rune's
result goes back as a tool result answering a tool call: the slot a model is trained to read as data."""

import json

from .mind import Message

ROLE = {"user": "user", "gandalf": "assistant", "harness": "user", "outside": "user"}
CAST = {"name": "cast", "description": "Cast a rune.", "input_schema": {"type": "object"}}  # Claude wants a replayed tool declared


def wire(prompt: str | list[Message], pair) -> list[dict]:
    """pair(id, message) is a cast and its result in the provider's own form. A bare prompt is one message from the user."""
    said = [Message("user", prompt)] if isinstance(prompt, str) else prompt
    return [part for at, message in enumerate(said)
            for part in (pair(f"cast_{at}", message) if message.cast else [{"role": ROLE[message.source], "content": message.text}])]


def claude(id: str, message: Message) -> list[dict]:
    return [{"role": "assistant", "content": [{"type": "tool_use", "id": id, "name": "cast", "input": message.cast}]},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": id, "content": message.text}]}]


def responses(id: str, message: Message) -> list[dict]:
    """OpenAI's Responses API."""
    return [{"type": "function_call", "call_id": id, "name": "cast", "arguments": json.dumps(message.cast)},
            {"type": "function_call_output", "call_id": id, "output": message.text}]


def chat(id: str, message: Message) -> list[dict]:
    """Chat completions, as DeepSeek takes them."""
    call = {"id": id, "type": "function", "function": {"name": "cast", "arguments": json.dumps(message.cast)}}
    return [{"role": "assistant", "content": "", "tool_calls": [call]}, {"role": "tool", "tool_call_id": id, "content": message.text}]


def plain(id: str, message: Message) -> list[dict]:
    """For a provider not known to take a replayed tool call: the cast as Gandalf's own move, its result as a message."""
    return [{"role": "assistant", "content": json.dumps({"move": message.cast})}, {"role": "user", "content": message.text}]
