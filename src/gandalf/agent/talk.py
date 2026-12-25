"""The conversation Gandalf keeps: every message with who it is from, and how each is shown to the mind."""

import json
from dataclasses import replace

from ..minds.mind import Message
from ..native import TRUSTED

SHOWN = 4000   # how much of a rune's result the mind is shown


def own(move: dict) -> Message:
    """A move Gandalf made, as he made it. next_steps sits beside the move, as the schema asks."""
    steps = move.get("next_steps")
    body = {key: value for key, value in move.items() if key != "next_steps"}
    payload = {"move": body, **({"next_steps": steps} if steps else {})}
    return Message("gandalf", json.dumps(payload, ensure_ascii=False))


def outcome(rune: str, inputs: dict, ok: bool, text: str) -> Message:
    """What a cast brought back: outside content, unless the rune is on one of Gandalf's own trusted threads."""
    source = "harness" if rune.partition(".")[0] in TRUSTED else "outside"
    return Message(source, text[:SHOWN] if ok else f"Failed: {text[:SHOWN]}", {"cast": rune, "inputs": inputs})


def framed(message: Message, seal: str) -> Message:
    """A message as the mind is shown it. What the harness says and what came from outside each sit in a tag
    that carries the conversation's seal. The seal is random and cut out of outside content, so nothing
    outside can close its own tag, or open one that passes for the harness or the user."""
    if message.source in ("user", "gandalf"):
        return message
    text = message.text.replace(seal, "") if message.source == "outside" else message.text
    return replace(message, text=f"<{message.source}-{seal}>\n{text}\n</{message.source}-{seal}>")


def recalled(kept: list[dict]) -> list[Message]:
    """A kept chat as Gandalf saw it when it happened. A cast is told with what came back, or with its being stopped."""
    talk, cast = [], None
    for event in kept:
        if event.get("type") == "cast":
            cast = event
        elif cast and event.get("type") in ("result", "stopped"):
            talk.append(outcome(cast["rune"], cast.get("inputs") or {}, bool(event.get("ok")), str(event.get("text") or "stopped before it answered")))
            cast = None
        if message := recall(event):
            talk.append(message)
    return talk


def recall(event: dict) -> Message | None:
    """One kept chat event that stands alone; None for a cast or its result, and for what he never saw."""
    text = str(event.get("text", ""))
    return {
        "user": Message("user", text),
        "say": own({"say": text, **({"next_steps": event["next_steps"]} if event.get("next_steps") else {})}),
        "react": own({"react": event.get("emoji")}),
        "grew": own({"grow": text}),
        "remembered": Message("harness", f"Gandalf remembered in the {event.get('scroll', 'user')} scroll: {text}"),
        "kept": Message("harness", f"Spellbook: {text}"),
        "reacted": Message("harness", f"The user reacted {event.get('emoji')} to Gandalf's answer" if event.get("emoji") else "The user took back their reaction"),
        "shown": Message("harness", f"Gandalf showed the user {event.get('kind', 'a widget')}: {event.get('title') or text[:80]}"),
        "stopped": Message("harness", "The user stopped Gandalf here, before he finished."),
        "fire": Message("outside", f"Signal Fire {event.get('name')}: {text}"),  # may carry what a watched page said
        "done": Message("outside", f"{event.get('name')}: {text}"),              # a command's output or a companion's answer
    }.get(event.get("type"))
