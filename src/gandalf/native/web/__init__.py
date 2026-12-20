"""web: search and fetch, read only. Nothing of the user's goes with a request: no cookies, no
sign-in, no saved data. Addresses on this machine or a private network are refused."""

import ipaddress
import re
import socket
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import httpx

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
    text = str(reader)
    found = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", found.group(1)).strip() if found else ""
    return f"{title}\n\n{text}" if title and title not in text else text


async def page_text(url: str) -> tuple[str, str]:
    """A public page's address after its redirects, and its readable text. Each hop is checked, so a redirect
    cannot lead somewhere private."""
    async with httpx.AsyncClient(headers=AGENT, timeout=20, follow_redirects=False) as web:
        for _ in range(5):
            reply = await web.get(public(url))
            if not reply.is_redirect:
                break
            url = urljoin(url, reply.headers["location"])
    reply.raise_for_status()
    return url, readable(reply.text) if "html" in reply.headers.get("content-type", "") else reply.text
