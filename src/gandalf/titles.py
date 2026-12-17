"""Chat titles: a model names each new chat from its first message, so the title says what the chat is about."""

from pydantic import BaseModel, Field

from . import watch
from .chats import TITLE

SYSTEM = (
    "You name a chat. The message is the first thing the user said in a new conversation with their personal assistant. "
    "Reply with a title of two to six plain words saying what the conversation is about, in the language of the message. "
    "No quotation marks and no full stop."
)


class Name(BaseModel):
    title: str = Field(description="two to six plain words about what the conversation is about")


async def ask(summon, first: str) -> str:
    """The title a model gives a new chat from its first message. A model that cannot answer raises."""
    asked = watch.caller.set("title")
    try:
        reply = await summon().ask(SYSTEM, first, Name)
    finally:
        watch.caller.reset(asked)
    return " ".join(reply.title.split()).strip(" .\"'")[:TITLE]
