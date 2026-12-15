"""Safety rules. The harness, not the model, decides what may be pressed without asking."""

import re
from urllib.parse import urldefrag, urlencode, urlsplit

from .atlas import Control, Sighting

WRITE_WORDS = set(
    "delete remove destroy sign signout log logout unsubscribe cancel buy purchase pay checkout "
    "send submit add rate vote like follow unfollow friend join leave edit update save create "
    "report flag block invite accept decline confirm reset borrow".split()
)


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z]+", text.lower()))


def kind_of(control: Control) -> str:
    """navigate and input change nothing; anything else is treated as a write."""
    if control.tag == "a":
        address = urlsplit(control.href)
        risky = words(control.name) | words(address.path) | words(address.query)
        return "write" if risky & WRITE_WORDS else "navigate"
    if not control.in_form or control.form_method != "get" or words(control.name) & WRITE_WORDS:
        return "write"
    return "navigate" if control.tag == "button" or control.type == "submit" else "input"


def inside(url: str, base_url: str) -> bool:
    return urlsplit(url).netloc == urlsplit(base_url).netloc


def safe_urls(sighting: Sighting, base_url: str, probes: list[str], allowed=lambda url: True) -> list[str]:
    """Where exploring may go next: safe links robots are allowed to follow, and search forms
    answered with a probe word. A probe is one search the user chose, so robots.txt does not bar it."""
    links = [urldefrag(c.href).url for c in sighting.controls if c.tag == "a" and c.kind == "navigate"]
    links = [url for url in links if allowed(url)]
    searches = [
        f"{c.form_action}?{urlencode({c.field: probe})}"
        for c in sighting.controls if c.kind == "input" and c.field and c.type in ("", "text", "search")
        for probe in probes
    ]
    return [url for url in links + searches if url.startswith("http") and inside(url, base_url)]
