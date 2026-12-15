"""web: search and fetch, read only. Nothing of the user's goes with a request: no cookies, no
sign-in, no saved data. Addresses on this machine or a private network are refused."""

import ipaddress
import re
import socket
from html.parser import HTMLParser
from urllib.parse import urlsplit

SHOWN = 12_000
AGENT = {"user-agent": "Gandalf/0.1 (personal agent; read only)"}


def public(url: str) -> str:
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError(f"{url} is not a web address")
    for *_, address in socket.getaddrinfo(parts.hostname, parts.port or 443):
        ip = ipaddress.ip_address(address[0])
        if not ip.is_global:
            raise ValueError(f"{parts.hostname} is on this machine or a private network")
    return url


class Text(HTMLParser):
    """A page's readable text: no scripts, styles or markup."""

    SKIP = {"script", "style", "noscript", "svg", "head"}

    def __init__(self):
        super().__init__()
        self.parts, self.skipping = [], 0

    def handle_starttag(self, tag, attrs):
        self.skipping += tag in self.SKIP
        if tag in ("p", "br", "li", "h1", "h2", "h3", "tr", "div"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        self.skipping -= tag in self.SKIP and self.skipping > 0

    def handle_data(self, data):
        if not self.skipping:
            self.parts.append(data)

    def __str__(self):
        return re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", "".join(self.parts))).strip()


def readable(html: str) -> str:
    reader = Text()
    reader.feed(html)
    return str(reader)
