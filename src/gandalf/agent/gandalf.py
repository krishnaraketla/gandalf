"""Gandalf: hears a request, weaves runes one move at a time, and answers."""

import json
from datetime import datetime
from pathlib import Path

from ..errors import MindFailed
from ..gate import Doorkeeper
from ..home import Home
from ..minds import Mind
from ..native import TRUSTED
from .moves import Reply, as_dict, typed

PROMPT = (Path(__file__).parent / "prompt.md").read_text()
ASK = """Now: {now}

Runes:
{runes}

Spells:
{spells}

Signal Fires:
{fires}

Chronicle:
{chronicle}

Conversation:
{talk}

Your next move:"""
MOVES = 12     # the most moves one request may take
SHOWN = 4000   # how much of a rune's result the mind is shown
TRIED = 100    # how much of a rune's result is said when a turn runs out of moves


class Gandalf:
    def __init__(self, mind: Mind, threads: dict, home: Home, door: Doorkeeper, kept: list[dict] = ()):
        """kept: a chat's events so far, so Gandalf picks up where it left off."""
        self.mind, self.threads, self.home, self.door = mind, threads, home, door
        self.talk: list[str] = [line for event in kept if (line := recall(event))]

    async def hear(self, said: str, spell_name: str = "", about: str = ""):
        """Yields what happens as it happens: each cast and its result, then the answer.
        A casting runs a saved spell when spell_name is given; an ad-hoc weave leaves it empty.
        about is the id of the user's message, which a reaction is attached to."""
        self.talk.append(f"User: {said}")
        wove, tried, answer = [], [], ""
        for _ in range(MOVES):
            move = await self.decide()
            if rune := move.get("cast"):
                inputs = move.get("inputs") or {}
                yield {"type": "cast", "rune": rune, "inputs": inputs}
                ok, result = await self.cast(rune, inputs)
                wove.append(rune)
                tried.append(f"{rune} {'worked' if ok else 'failed'}: {result[:TRIED]}")
                self.talk += [f"Gandalf cast {rune} {json.dumps(inputs)}", f"{'Result' if ok else 'Failed'}: {result[:SHOWN]}"]
                yield {"type": "result", "ok": ok, "text": result}
            elif emoji := move.get("react"):
                if not about:  # a Signal Fire's turn has no message to react to
                    self.talk.append("Not reacted: there is no message here to react to.")
                    continue
                yield {"type": "react", "of": about, "emoji": emoji}
                self.talk.append(f"Gandalf reacted {emoji} to the user's message.")
            elif growth := move.get("grow"):
                if self.door.away:  # a soul changes in a conversation with the user, never alone
                    self.talk.append("Not grown: your soul changes only while the user is here.")
                    continue
                self.home.soul.grow(growth)
                self.home.record.note("soul", grew=growth)
                self.talk.append(f"Gandalf added to his soul: {growth}")
                yield {"type": "grew", "text": growth}
            else:
                answer = str(move["say"])
                break
        if not answer:  # out of moves: say what was tried and what got in the way, so the user can say carry on
            answer = f"I stopped after {MOVES} moves without finishing."
            if tried:
                answer += " The last steps were: " + "; ".join(tried[-4:])
        self.talk.append(f"Gandalf: {answer}")
        self.home.record.note("casting", spell_name=spell_name, request=said, wove=wove, answer=answer)
        yield {"type": "say", "text": answer}

    async def decide(self) -> dict:
        book = self.home.spellbook
        ask = ASK.format(
            now=datetime.now().astimezone().strftime("%A %Y-%m-%d %H:%M %Z"),
            runes=await self.runes(), talk="\n".join(self.talk), chronicle=self.home.chronicle.read() or "(empty)",
            spells="\n".join(f"- /{spell.name}: {spell.words}" for spell in book.spells().values()) or "(none)",
            fires="\n".join(f"- {f.name}: {f.when}, {f.does()}" for f in book.fires()) or "(none)",
        )
        problem = ""
        for _ in range(2):
            try:
                reply = await self.mind.ask(f"{self.home.soul.read()}\n---\n\n{PROMPT}", ask + problem, Reply)
                return as_dict(reply.move)
            except ValueError as rejected:
                problem = f"\n\nYour last reply was rejected: {rejected}"
        raise MindFailed(f"the mind gave no usable move.{problem}")

    async def runes(self) -> str:
        return "\n".join([
            f"- {app}.{tool.name}({needs(tool.input_schema)}): {tool.description}"
            for app, thread in self.threads.items() for tool in (await thread.list_tools()).tools
        ])

    async def cast(self, rune: str, inputs: dict) -> tuple[bool, str]:
        app, _, name = rune.partition(".")
        if app not in TRUSTED:
            self.door.heard = True  # what comes back is outside content; memories written after it stay unconfirmed
        if app not in self.threads:
            return False, f"there is no rune named {rune}"
        tools = (await self.threads[app].list_tools()).tools
        schema = next((tool.input_schema for tool in tools if tool.name == name), {})
        result = await self.threads[app].call_tool(name, typed(schema, inputs))
        return not result.is_error, " ".join(part.text for part in result.content if hasattr(part, "text")) or "(nothing)"


def needs(schema: dict) -> str:
    """A rune's inputs by name, with the type of any that is not a string."""
    kinds = {name: spec.get("type", "string") for name, spec in schema.get("properties", {}).items()}
    return ", ".join(name if kind == "string" else f"{name}: {kind}" for name, kind in kinds.items())


def recall(event: dict) -> str:
    """One kept chat event as Gandalf saw it when it happened; "" for what he never saw."""
    text = str(event.get("text", ""))
    return {
        "user": f"User: {text}",
        "cast": f"Gandalf cast {event.get('rune')} {json.dumps(event.get('inputs'))}",
        "result": f"{'Result' if event.get('ok') else 'Failed'}: {text[:SHOWN]}",
        "remembered": f"Gandalf remembered in the {event.get('scroll', 'user')} scroll: {text}",
        "kept": f"Spellbook: {text}",
        "grew": f"Gandalf added to his soul: {text}",
        "say": f"Gandalf: {text}",
        "fire": f"Signal Fire {event.get('name')}: {text}",
        "react": f"Gandalf reacted {event.get('emoji')} to the user's message",
        "stopped": "The user stopped Gandalf here, before he finished.",
    }.get(event.get("type"), "")
