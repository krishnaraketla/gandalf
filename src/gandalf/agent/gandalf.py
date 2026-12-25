"""Gandalf: hears a request, weaves runes one move at a time, and answers."""

import asyncio
import json
import secrets
from datetime import datetime

from .. import watch
from ..watch.stamp import facts
from ..errors import MindFailed
from ..gate import Doorkeeper
from ..home import Home
from ..minds import Mind
from ..minds.mind import Message
from .casting import cast
from .moves import Reply, as_dict
from .sheet import PROMPT, nudge, ready
from .talk import framed, outcome, own, recalled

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
        finally:
            watch.caller.reset(asked)

    async def _moves(self, said: str, spell_name: str, about: str, turn):
        self.talk.append(Message("user", said))
        self.rejected = 0
        wove, tried, answer, seen, repeats, moves = [], [], "", set(), 0, 0
        for moves in range(1, self.most + 1):
            self.door.heard = any(message.source == "outside" for message in self.talk)  # anywhere in the chat, not only this turn
            move = await self.decide(first=not wove)
            steps = str(move.get("next_steps") or "").strip()
            if rune := move.get("cast"):
                inputs = move.get("inputs") or {}
                repeats += (rune, json.dumps(inputs, sort_keys=True)) in seen  # the same cast again: a loop starting
                seen.add((rune, json.dumps(inputs, sort_keys=True)))
                yield {"type": "cast", "rune": rune, "inputs": inputs}
                ok, result = await cast(self.threads, rune, inputs)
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
                text = str(move["say"])
                if steps:  # next_steps still holds work, so this say does not end the turn
                    yield {"type": "say", "text": text, "next_steps": steps}
                    self.talk.append(own({"say": text, "next_steps": steps}))
                    continue
                answer = text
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

    async def decide(self, first: bool = True) -> dict:
        sheet, filled = await ready(self.home, self.threads)
        clock = f"Now: {datetime.now().astimezone().strftime('%A %Y-%m-%d %H:%M %Z')}"
        sizes = {name: len(text) for name, text in filled.items()}
        soul, problem = self.home.soul.read(), ""
        measured = watch.parts.set({"soul": len(soul), "rules": len(PROMPT), **sizes,
                                    "rest": len(sheet) - sum(sizes.values()) + len(clock),
                                    "talk": sum(len(message.text) for message in self.talk)})
        try:
            for _ in range(2):
                try:
                    said = [Message("harness", sheet), *self.talk, Message("harness", f"{clock}\n\nYour next move:{nudge(first)}{problem}")]
                    reply = await self.mind.ask(f"{soul}\n---\n\n{PROMPT}", [framed(message, self.seal) for message in said], Reply)
                    return {**as_dict(reply.move), "next_steps": reply.next_steps}
                except ValueError as rejected:
                    problem = f"\n\nYour last reply was rejected: {rejected}"
                    self.rejected += 1  # an unusable move: counted on the turn
        finally:
            watch.parts.reset(measured)
        raise MindFailed(f"the mind gave no usable move.{problem}")
