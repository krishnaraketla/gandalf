"""Chat titles: a model names a new chat from its first message, tidied and kept to the title length."""

import asyncio

from gandalf.chats import TITLE
from gandalf.titles import ask


class Model:
    """Answers with the title it is given, and keeps what it was asked."""

    def __init__(self, title: str):
        self.title, self.asked = title, []

    async def ask(self, system: str, prompt: str, shape):
        self.asked.append(prompt)
        return shape(title=self.title)


def test_the_model_names_the_chat_from_the_message_and_the_name_is_tidied():
    model = Model('  "Garden plans for March."  ')
    assert asyncio.run(ask(lambda: model, "Plan my garden for March")) == "Garden plans for March"
    assert model.asked == ["Plan my garden for March"]


def test_a_long_name_is_kept_to_the_title_length():
    assert len(asyncio.run(ask(lambda: Model("word " * 40), "Anything"))) <= TITLE
