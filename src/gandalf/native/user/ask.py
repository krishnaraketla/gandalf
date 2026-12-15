from typing import Annotated

from .. import Kit, rune


@rune("read")
async def ask(kit: Kit, question: Annotated[str, "the one question that matters"],
              options: Annotated[str, "the choices, separated by |, such as Tuesday|Wednesday|Neither (a choice may then hold commas)"]) -> str:
    """Ask the user a question with choices and wait for their answer. They may also type their own."""
    listed = options if isinstance(options, list) else options.split("|" if "|" in options else ",")  # a mind may send a list
    choices = [str(option).strip() for option in listed if str(option).strip()]
    answer = await kit.door.choose(question, choices)
    return f"The user answered: {answer}" if answer else "The user did not answer."
