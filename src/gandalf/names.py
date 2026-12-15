"""Plain names: a spell, a fire and a thread are each kept in a file named after them."""

from typing import Annotated

from pydantic import StringConstraints

PLAIN = r"[a-z][a-z0-9_]*"
Name = Annotated[str, StringConstraints(pattern=f"^{PLAIN}$")]
