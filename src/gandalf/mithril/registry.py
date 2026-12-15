"""Finding apps that already speak MCP: a short starter list, then the official MCP Registry.
Anyone can publish to the Registry, so what it says is shown to the user, never trusted."""

import re
from pathlib import Path
from urllib.parse import quote

import httpx
import yaml

from .outside import SAFE_URL, Thread, brief

REGISTRY = "https://registry.modelcontextprotocol.io/v0.1/servers"
STARTERS = yaml.safe_load((Path(__file__).parent / "starters.yaml").read_text())
RUNNERS = {"npm": ["npx", "-y", "{identifier}@{version}"], "pypi": ["uvx", "{identifier}=={version}"]}


async def fetch(url: str, **params) -> dict:
    async with httpx.AsyncClient(timeout=20) as web:
        reply = await web.get(url, params=params)
    reply.raise_for_status()
    return reply.json()


async def seek(words: str, most: int = 20, get=fetch) -> list[dict]:
    """The Registry's current, active servers whose name contains the words."""
    listed = (await get(REGISTRY, search=words, version="latest", limit=most))["servers"]
    return [item["server"] for item in listed if status(item) == "active"]


async def entry(found: str, get=fetch) -> dict:
    """One server by its Registry name. A name the Registry does not know is a ValueError."""
    try:
        return (await get(f"{REGISTRY}/{quote(found, safe='')}/versions/latest"))["server"]
    except httpx.HTTPStatusError:
        raise ValueError(f"the MCP Registry has no server named {found}") from None


async def resolve(name: str, found: str, settings: dict[str, str] | None = None) -> Thread:
    """The card for a starter (by its name), a Registry server (by its Registry name), or an address."""
    starter = next((starter for starter in STARTERS if found in (starter["name"], starter.get("found"), starter.get("url"))), {})
    if url := starter.get("url") or (found if re.fullmatch(SAFE_URL, found) else ""):
        return Thread(name=name, url=url, scopes=starter.get("scopes", []), api=starter.get("api", False), secrets=starter.get("secrets", {}))
    return card_from(name, await entry(starter.get("found", found)), settings)


def starters(word: str) -> list[str]:
    """The starters that mention a word, one line each."""
    return [f"starter {s['name']}: {s['about']} [{s.get('found') or s['url']}]" for s in STARTERS if word.lower() in str(s).lower()]


def card_from(name: str, server: dict, settings: dict[str, str] | None = None) -> Thread:
    """The thread card for a Registry entry, or a ValueError saying why Gandalf cannot reach it yet.
    With settings given, every plain setting the server requires must be among them."""
    for remote in server.get("remotes", []):
        if remote.get("type") == "streamable-http" and "{" not in remote["url"]:
            return Thread(name=name, url=remote["url"], secrets=secret(remote.get("headers", [])), found=server["name"])
    for package in server.get("packages", []):
        runner, asks = RUNNERS.get(package.get("registryType")), package.get("environmentVariables", [])
        if runner and package.get("transport", {}).get("type") == "stdio" and package.get("version"):
            plain = {ask["name"] for ask in asks if ask.get("isRequired") and not ask.get("isSecret")}
            if settings is not None and (missing := sorted(plain - settings.keys())):
                raise ValueError(f"{server['name']} needs a value for {', '.join(missing)}; give each with --set NAME=value")
            return Thread(name=name, command=[part.format(**package) for part in runner], env=settings or {},
                          secrets=secret(asks), found=server["name"])
    raise ValueError(f"{server['name']} offers no way in that Gandalf can use yet (a fixed https address, or an npm or PyPI package)")


def way(server: dict) -> str:
    """One line on how it would be reached, for a listing."""
    try:
        card = card_from("x", server)
    except ValueError:
        return "cannot be reached yet"
    needs = f", needs {', '.join(card.secrets)}" if card.secrets else ""
    return (f"hosted at {card.url}" if card.url else f"runs {card.where}") + needs


def secret(asks: list[dict]) -> dict[str, str]:
    return {ask["name"]: brief(ask.get("description"), 80) for ask in asks if ask.get("isSecret")}


def status(item: dict) -> str:
    return item.get("_meta", {}).get("io.modelcontextprotocol.registry/official", {}).get("status", "")
