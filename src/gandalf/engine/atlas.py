"""The atlas: what the Explorer learned about an app, one sighting per kind of screen."""

import re
from urllib.parse import parse_qs, urlsplit

from pydantic import BaseModel


class Control(BaseModel):
    """Something on a page that can be pressed or typed into."""

    tag: str
    type: str = ""
    role: str = ""
    name: str = ""
    href: str = ""
    field: str = ""
    testid: str = ""
    id: str = ""
    in_form: bool = False
    form_method: str = ""
    form_action: str = ""
    kind: str = ""  # navigate, input or write; set by safety.kind_of


class Sighting(BaseModel):
    """One look at one page."""

    url: str
    title: str
    controls: list[Control]
    outline: str


class Atlas(BaseModel):
    app: str
    base_url: str
    screens: dict[str, Sighting] = {}


def pattern(url: str) -> str:
    """The screen a URL belongs to: ids become :id, and a query keeps only its keys."""
    parts = urlsplit(url)
    path = "/".join(":id" if re.search(r"\d", piece) else piece for piece in parts.path.split("/"))
    keys = sorted(parse_qs(parts.query, keep_blank_values=True))
    return (path or "/") + ("?" + "&".join(keys) if keys else "")
