"""Gandalf: hears a request, weaves runes one move at a time, and answers."""

import asyncio
import json
import re
import secrets
from datetime import datetime
from pathlib import Path

from opentelemetry import trace

from .. import watch
from ..watch.stamp import facts
from ..errors import MindFailed
from ..gate import Doorkeeper
from ..home import Home
from ..minds import Mind
from ..minds.mind import Message
from ..native import TRUSTED, found as native_families
from .moves import Reply, as_dict, typed
from .talk import SHOWN, framed, outcome, own, recalled

PROMPT = (Path(__file__).parent / "prompt.md").read_text()
SHEET = """Runes:
{runes}

Spells:
{spells}

Signal Fires:
{fires}

Chronicle:
{chronicle}"""
MOVES = 12     # the most moves one request may take
TRIED = 100    # how much of a rune's result is said when a turn runs out of moves


class Gandalf:
    def __init__(self, mind: Mind, threads: dict, home: Home, door: Doorkeeper, kept: list[dict] = (), moves: int = MOVES,
                 seal: str = ""):
        """kept: a chat's events so far, so Gandalf picks up where it left off. moves: the most one request may take.
        seal: this chat's code. Empty makes a new one, for a turn that is not kept in a chat."""
        self.mind, self.threads, self.home, self.door, self.most = mind, threads, home, door, moves
        self.talk: list[Message] = recalled(kept)
        self.seal = seal or secrets.token_hex(4)  # marks the harness's and the outside's tags; nothing outside knows it

    async def hear(self, said: str, spell_name: str = "", about: str = ""):
        """Yields what happens as it happens: each cast and its result, then the answer.
        A casting runs a saved spell when spell_name is given; an ad-hoc weave leaves it empty.
        about is the id of the user's message, which a reaction is attached to."""
        watch.here.set(self.home.root)  # this turn's model calls are measured into this home
        asked = watch.caller.set("turn")
        try:
            async for event in self._hear(said, spell_name, about):
                yield event
        finally:
            watch.caller.reset(asked)

    async def _hear(self, said: str, spell_name: str, about: str):
        with watch.span("invoke_agent gandalf", **{
            "gen_ai.operation.name": "invoke_agent", "gen_ai.conversation.id": self.door.chat or "",
            "gandalf.spell": spell_name, "gandalf.turn.unattended": self.door.away, **facts(self.most),
        }) as turn:
            watch.content(turn, request=said)
            try:
                async for event in self._moves(said, spell_name, about, turn):
                    yield event
            except asyncio.CancelledError:
                turn.set_attribute("gandalf.turn.outcome", "stopped")
                raise
            except Exception:
                turn.set_attribute("gandalf.turn.outcome", "failed")
                raise

    async def _moves(self, said: str, spell_name: str, about: str, turn):
        self.talk.append(Message("user", said))
        self.rejected = 0
        wove, tried, answer, seen, repeats, moves = [], [], "", set(), 0, 0
        for moves in range(1, self.most + 1):
            self.door.heard = any(message.source == "outside" for message in self.talk)  # anywhere in the chat, not only this turn
            move = await self.decide()
            if rune := move.get("cast"):
                inputs = move.get("inputs") or {}
                repeats += (rune, json.dumps(inputs, sort_keys=True)) in seen  # the same cast again: a loop starting
                seen.add((rune, json.dumps(inputs, sort_keys=True)))
                yield {"type": "cast", "rune": rune, "inputs": inputs}
                ok, result = await self.cast(rune, inputs)
                wove.append(rune)
                tried.append(f"{rune} {'worked' if ok else 'failed'}: {result[:TRIED]}")
                self.talk.append(outcome(rune, inputs, ok, result))
                yield {"type": "result", "ok": ok, "text": result}
            elif emoji := move.get("react"):
                if not about:  # a Signal Fire's turn has no message to react to
                    self.talk.append(Message("harness", "Not reacted: there is no message here to react to."))
                    continue
                yield {"type": "react", "of": about, "emoji": emoji}
                self.talk.append(own({"react": emoji}))
            elif growth := move.get("grow"):
                if self.door.away:  # a soul changes in a conversation with the user, never alone
                    self.talk.append(Message("harness", "Not grown: your soul changes only while the user is here."))
                    continue
                self.home.soul.grow(growth)
                self.home.record.note("soul", grew=growth)
                self.talk.append(own({"grow": growth}))
                yield {"type": "grew", "text": growth}
            else:
                answer = str(move["say"])
                break
        turn.set_attributes({"gandalf.turn.moves": moves, "gandalf.turn.casts": len(wove), "gandalf.turn.repeats": repeats,
                             "gandalf.turn.rejected": self.rejected,
                             "gandalf.turn.outcome": "answered" if answer else "out_of_moves"})
        if not answer:  # out of moves: say what was tried and what got in the way, so the user can say carry on
            answer = f"I stopped after {self.most} moves without finishing."
            if tried:
                answer += " The last steps were: " + "; ".join(tried[-4:])
        self.talk.append(own({"say": answer}))
        watch.content(turn, answer=answer)
        self.home.record.note("casting", spell_name=spell_name, request=said, wove=wove, answer=answer)
        yield {"type": "say", "text": answer, **watch.marks()}

    async def decide(self) -> dict:
        book = self.home.spellbook
        filled = {
            "runes": await self.runes(), "chronicle": self.home.chronicle.read() or "(empty)",
            "spells": "\n".join(f"- /{spell.name}: {spell.words}" for spell in book.spells().values()) or "(none)",
            "fires": "\n".join(f"- {f.name}: {f.when}, {f.does()}" for f in book.fires()) or "(none)",
        }
        sheet = SHEET.format(**filled)
        clock = f"Now: {datetime.now().astimezone().strftime('%A %Y-%m-%d %H:%M %Z')}"
        sizes = {name: len(text) for name, text in filled.items()}
        soul, problem = self.home.soul.read(), ""
        measured = watch.parts.set({"soul": len(soul), "rules": len(PROMPT), **sizes,
                                    "rest": len(sheet) - sum(sizes.values()) + len(clock),
                                    "talk": sum(len(message.text) for message in self.talk)})
        try:
            for _ in range(2):
                try:
                    said = [Message("harness", sheet), *self.talk, Message("harness", f"{clock}\n\nYour next move:{problem}")]
                    reply = await self.mind.ask(f"{soul}\n---\n\n{PROMPT}", [framed(message, self.seal) for message in said], Reply)
                    return as_dict(reply.move)
                except ValueError as rejected:
                    problem = f"\n\nYour last reply was rejected: {rejected}"
                    self.rejected += 1  # an unusable move: counted on the turn
        finally:
            watch.parts.reset(measured)
        raise MindFailed(f"the mind gave no usable move.{problem}")

    async def runes(self) -> str:
        families = native_families()
        native = [app for app in sorted(families) if app in self.threads]
        threads = [app for app in sorted(self.threads) if app not in families]
        groups = []
        for app in native + threads:
            tools = sorted((await self.threads[app].list_tools()).tools, key=lambda tool: tool.name)
            lines = [f"- {app}.{tool.name}({needs(tool.input_schema or {})}): {short(tool.description)}" for tool in tools]
            groups.append(app + "\n" + "\n".join(lines))
        return "\n\n".join(groups)

    async def cast(self, rune: str, inputs: dict) -> tuple[bool, str]:
        app = rune.partition(".")[0]
        with watch.span(f"execute_tool {rune}", **{"gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": rune,
                                                   "gandalf.rune.app": app, "gandalf.rune.outside": app not in TRUSTED}) as span:
            watch.content(span, inputs=inputs)
            ok, text = await self.reach(rune, inputs)
            span.set_attributes({"gandalf.rune.ok": ok, "gandalf.rune.chars": len(text), "gandalf.rune.clipped": len(text) > SHOWN})
            watch.content(span, result=text)
            if not ok:
                watch.fail(span)
            return ok, text

    async def reach(self, rune: str, inputs: dict) -> tuple[bool, str]:
        app, _, name = rune.partition(".")
        if app not in self.threads:
            trace.get_current_span().set_attribute("gandalf.rune.unknown", True)
            return False, f"there is no rune named {rune}"
        tools = (await self.threads[app].list_tools()).tools
        schema = next((tool.input_schema for tool in tools if tool.name == name), {})
        result = await self.threads[app].call_tool(name, typed(schema, inputs))
        return not result.is_error, " ".join(part.text for part in result.content if hasattr(part, "text")) or "(nothing)"


def needs(schema: dict) -> str:
    """A rune's inputs by name, with the type of any that is not a string."""
    kinds = {name: spec.get("type", "string") for name, spec in schema.get("properties", {}).items()}
    return ", ".join(name if kind == "string" else f"{name}: {kind}" for name, kind in kinds.items())


CAVEAT = re.compile(
    r"\b(not|never|only|unless|until|asks?|approv\w*|password|secret|maker|third-party|"
    r"official|checkout|payment|paying|instead|cannot|can't|empty|exactly|exact|stays?|"
    r"nothing|needs?|replaces?|sent|sends|may|fetch|then|background|minutes)\b"
)


def short(description: str) -> str:
    """The first sentence, plus later sentences that keep a caveat or name another rune."""
    text = " ".join((description or "").split())
    kind = ""
    if text.endswith(")") and " (" in text:
        body, tail = text.rsplit(" (", 1)
        kind = f" ({tail}"
    else:
        body = text
    sentences = [part.strip() for part in body.split(". ") if part.strip()]
    if not sentences:
        return text
    kept = [sentences[0].rstrip(".")]
    for sentence in sentences[1:]:
        if CAVEAT.search(sentence.lower()) or any("." in word.strip(".,;:") for word in sentence.split()):
            kept.append(sentence.rstrip("."))
    return ". ".join(kept) + "." + kind
