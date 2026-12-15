"""Mithril threads to apps that already speak MCP. Their tools were written by someone else, so each
is pinned as it was when the user admitted it, and one that changes afterwards is withdrawn."""

import hashlib
import json
import re
from pathlib import Path

import yaml
from mcp.types import Tool
from pydantic import BaseModel, model_validator

from ..engine.safety import WRITE_WORDS, words
from ..names import PLAIN, Name

SAFE_URL = r"https://\S+|http://(localhost|127\.0\.0\.1)(:\d+)?(/\S*)?"  # plain http only to this machine


class Pinned(BaseModel):
    reads: bool  # False: every call waits at the approval gate
    mark: str    # the tool's fingerprint when it was admitted


class Thread(BaseModel):
    """One outside MCP server: a hosted one at a url, or a program started on this machine."""

    name: Name
    url: str = ""
    command: list[str] = []
    env: dict[str, str] = {}      # plain settings for the program
    secrets: dict[str, str] = {}  # header (url) or environment variable (command) -> what it is; values stay in the Strong Box
    found: str = ""               # its name in the MCP Registry, if it came from there
    api: bool = False             # the url is an OpenAPI spec: its operations are called directly, each a tool
    sign_in: bool = False         # it asks for an OAuth sign-in; the tokens stay in the Strong Box too
    scopes: list[str] = []        # what to ask for at that sign-in; empty means whatever the server names
    tools: dict[str, Pinned] = {}

    @model_validator(mode="after")
    def makes_sense(self):
        if bool(self.url) == bool(self.command):
            raise ValueError("a thread goes to either a url or a command")
        if self.url and not re.fullmatch(SAFE_URL, self.url):
            raise ValueError(f"a thread's url must be https, not {self.url!r}")
        return self

    @property
    def where(self) -> str:
        return self.url or " ".join(self.command)


class Threads:
    def __init__(self, root: Path):
        self.root = Path(root)

    def save(self, card: Thread) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / f"{card.name}.yaml").write_text(yaml.safe_dump(card.model_dump(), sort_keys=False))

    def cut(self, name: str) -> None:
        if re.fullmatch(PLAIN, name):
            (self.root / f"{name}.yaml").unlink(missing_ok=True)

    def all(self) -> list[Thread]:
        return [Thread(**yaml.safe_load(file.read_text())) for file in sorted(self.root.glob("*.yaml"))]


def mark(tool: Tool) -> str:
    """Changes whenever the tool's name, description or inputs do."""
    return hashlib.sha256(json.dumps([tool.name, tool.description, tool.input_schema], sort_keys=True).encode()).hexdigest()


def reads(tool: Tool) -> bool:
    """A read only if its server says so and its name does not say otherwise. The harness decides, not the server."""
    return bool(tool.annotations and tool.annotations.read_only_hint) and not words(tool.name) & WRITE_WORDS


def brief(text: str | None, most: int = 300) -> str:
    """Someone else's words, made safe to show: one line, printable, not too long."""
    return "".join(ch for ch in " ".join((text or "").split()) if ch.isprintable())[:most]


def why(problem: BaseException) -> str:
    """The one underlying reason a connection failed, in a line."""
    while isinstance(problem, BaseExceptionGroup):
        problem = problem.exceptions[0]
    return brief(str(problem)) or type(problem).__name__
